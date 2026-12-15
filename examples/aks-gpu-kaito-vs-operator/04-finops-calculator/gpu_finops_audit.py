#!/usr/bin/env python3
"""Auditor CLI de FinOps & SRE para Pools GPU NVIDIA no AKS (KAITO / GPU Operator).

Lê métricas DCGM Exporter (via Prometheus/Azure Managed Prometheus ou modo --demo)
e gera um diagnóstico técnico + estimativa de desperdício mensal e recomendação
arquitetural (KAITO, Time-Slicing, MIG ou KEDA Scale-to-Zero).

Uso:
    python gpu_finops_audit.py --demo
    python gpu_finops_audit.py --prometheus-url https://<ws>.prometheus.monitor.azure.com --bearer-token <TOKEN>
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


# Preços de referência aproximados Pay-As-You-Go (East US, USD/hora) para fins didáticos de FinOps.
# Sempre valide na Azure Pricing Calculator / Retail Prices API para sua região e contrato.
AZURE_GPU_HOURLY_USD: dict[str, float] = {
    "Standard_NC4as_T4_v3": 0.526,
    "Standard_NV36ads_A10_v5": 1.65,
    "Standard_NC24ads_A100_v4": 3.67,
    "Standard_NC40ads_H100_v5": 6.98,
    "Standard_ND96isr_H100_v5": 98.32,
}

HOURS_PER_MONTH = 730


@dataclass
class GPUNodeSnapshot:
    node: str
    pool: str
    environment: str
    sku: str
    gpu_model: str
    gpu_util_pct: float
    vram_used_gib: float
    vram_total_gib: float
    temp_c: float
    xid_errors_24h: int


def load_demo_snapshots() -> list[GPUNodeSnapshot]:
    """Retorna 4 cenários reais típicos encontrados em auditorias FinOps de AKS."""
    return [
        GPUNodeSnapshot(
            node="aks-gput4dev-102938-vmss000000",
            pool="gput4dev",
            environment="dev",
            sku="Standard_NC4as_T4_v3",
            gpu_model="NVIDIA T4 (16GB)",
            gpu_util_pct=11.4,
            vram_used_gib=3.1,
            vram_total_gib=16.0,
            temp_c=44.0,
            xid_errors_24h=0,
        ),
        GPUNodeSnapshot(
            node="aks-kaito-phi4-vmss000001",
            pool="kaito-staging",
            environment="staging",
            sku="Standard_NC24ads_A100_v4",
            gpu_model="NVIDIA A100 (80GB)",
            gpu_util_pct=1.8,
            vram_used_gib=18.2,
            vram_total_gib=80.0,
            temp_c=37.0,
            xid_errors_24h=0,
        ),
        GPUNodeSnapshot(
            node="aks-gpua100-prod-vmss000002",
            pool="gpua100prod",
            environment="prod",
            sku="Standard_NC24ads_A100_v4",
            gpu_model="NVIDIA A100 (80GB)",
            gpu_util_pct=29.5,
            vram_used_gib=17.4,
            vram_total_gib=80.0,
            temp_c=56.0,
            xid_errors_24h=0,
        ),
        GPUNodeSnapshot(
            node="aks-gpuh100-llm-vmss000003",
            pool="gpuh100llm",
            environment="prod",
            sku="Standard_NC40ads_H100_v5",
            gpu_model="NVIDIA H100 (80GB)",
            gpu_util_pct=84.2,
            vram_used_gib=75.1,
            vram_total_gib=80.0,
            temp_c=78.0,
            xid_errors_24h=2,
        ),
    ]


def query_prometheus(base_url: str, promql: str, token: str | None) -> list[dict]:
    url = f"{base_url.rstrip('/')}/api/v1/query?{urllib.parse.urlencode({'query': promql})}"
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            if payload.get("status") != "success":
                raise RuntimeError(f"Prometheus retornou status={payload.get('status')}")
            return payload["data"]["result"]
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Falha ao consultar Prometheus ({url}): {exc}") from exc


def fetch_live_snapshots(prom_url: str, token: str | None, default_sku: str) -> list[GPUNodeSnapshot]:
    util_rows = query_prometheus(prom_url, "avg by (node, modelName) (DCGM_FI_DEV_GPU_UTIL)", token)
    used_rows = query_prometheus(prom_url, "avg by (node) (DCGM_FI_DEV_FB_USED)", token)
    free_rows = query_prometheus(prom_url, "avg by (node) (DCGM_FI_DEV_FB_FREE)", token)
    temp_rows = query_prometheus(prom_url, "max by (node) (DCGM_FI_DEV_GPU_TEMP)", token)
    xid_rows = query_prometheus(prom_url, "sum by (node) (increase(DCGM_FI_DEV_XID_ERRORS[24h]))", token)

    used_map = {r["metric"].get("node", "unknown"): float(r["value"][1]) / 1024.0 for r in used_rows}
    free_map = {r["metric"].get("node", "unknown"): float(r["value"][1]) / 1024.0 for r in free_rows}
    temp_map = {r["metric"].get("node", "unknown"): float(r["value"][1]) for r in temp_rows}
    xid_map = {r["metric"].get("node", "unknown"): int(float(r["value"][1])) for r in xid_rows}

    snapshots: list[GPUNodeSnapshot] = []
    for row in util_rows:
        node = row["metric"].get("node", "unknown")
        model = row["metric"].get("modelName", "NVIDIA GPU")
        used_gib = used_map.get(node, 0.0)
        free_gib = free_map.get(node, 0.0)
        total_gib = max(used_gib + free_gib, 1.0)
        snapshots.append(
            GPUNodeSnapshot(
                node=node,
                pool=node.split("-")[1] if "-" in node else "gpu-pool",
                environment="prod",
                sku=default_sku,
                gpu_model=model,
                gpu_util_pct=float(row["value"][1]),
                vram_used_gib=used_gib,
                vram_total_gib=total_gib,
                temp_c=temp_map.get(node, 0.0),
                xid_errors_24h=xid_map.get(node, 0),
            )
        )
    return snapshots


def evaluate_snapshot(s: GPUNodeSnapshot) -> tuple[str, str, float]:
    """Retorna (status, recomendacao, economia_mensal_estimada_usd)."""
    hourly = AZURE_GPU_HOURLY_USD.get(s.sku, 3.67)
    monthly_cost = hourly * HOURS_PER_MONTH
    vram_pct = (s.vram_used_gib / s.vram_total_gib) * 100.0

    if s.xid_errors_24h > 0:
        return (
            "CRITICO (SRE)",
            f"{s.xid_errors_24h} erro(s) Xid + VRAM {vram_pct:.0f}% -> Cordon/drain preventivo e revisar vLLM gpu-memory-utilization",
            0.0,
        )
    if s.gpu_util_pct < 5.0:
        return (
            "OCIOSA (FINOPS)",
            "GPU < 5% -> Aplicar KEDA scale-to-zero + NAP/Karpenter (ou desligar Workspace KAITO fora do expediente)",
            monthly_cost * 0.70,
        )
    if vram_pct < 30.0 and s.environment in {"dev", "staging", "qa"}:
        return (
            "SUBUTILIZADA (DEV)",
            "Ativar GPU Operator Time-Slicing (4x) para consolidar workloads de dev/QA em menos VMs",
            monthly_cost * 0.60,
        )
    if vram_pct < 35.0 and s.environment == "prod" and s.vram_total_gib >= 40.0:
        return (
            "CANDIDATA MIG (PROD)",
            "VRAM < 35% em GPU 80GB -> Particionar via MIG (ex.: 2x 1g.10gb + 1x 3g.40gb) com isolamento físico",
            monthly_cost * 0.45,
        )
    if vram_pct > 92.0:
        return (
            "RISCO OOM (SRE)",
            "VRAM > 92% -> Ajustar max-model-len/quantização FP8 ou escalar horizontalmente",
            0.0,
        )
    return ("SAUDAVEL", "Utilização equilibrada; manter monitoramento DCGM contínuo.", 0.0)


def render_report(snapshots: list[GPUNodeSnapshot], as_markdown: bool = False) -> str:
    lines: list[str] = []
    total_monthly = 0.0
    total_savings = 0.0

    if as_markdown:
        lines.append("# Relatório FinOps & SRE — GPUs NVIDIA no AKS\n")
        lines.append("| Nó / Pool | SKU Azure | GPU Util | VRAM | Temp / Xid | Status | Economia Est./mês | Recomendação |")
        lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |")
    else:
        lines.append("=" * 108)
        lines.append("  AZURE AKS + NVIDIA GPU FINOPS & SRE AUDIT (DCGM TELEMETRY)")
        lines.append("=" * 108)

    for s in snapshots:
        hourly = AZURE_GPU_HOURLY_USD.get(s.sku, 3.67)
        monthly = hourly * HOURS_PER_MONTH
        vram_pct = (s.vram_used_gib / s.vram_total_gib) * 100.0
        status, rec, savings = evaluate_snapshot(s)
        total_monthly += monthly
        total_savings += savings

        if as_markdown:
            lines.append(
                f"| `{s.pool}` ({s.environment}) | `{s.sku}` | {s.gpu_util_pct:.1f}% | "
                f"{s.vram_used_gib:.1f}/{s.vram_total_gib:.0f} GiB ({vram_pct:.0f}%) | "
                f"{s.temp_c:.0f}°C / {s.xid_errors_24h} Xid | **{status}** | "
                f"${savings:,.0f} | {rec} |"
            )
        else:
            lines.append(
                f"\n[{status}] Pool: {s.pool} ({s.environment}) | Nó: {s.node}"
            )
            lines.append(
                f"  SKU: {s.sku} (~${monthly:,.0f}/mês) | {s.gpu_model} | "
                f"Compute: {s.gpu_util_pct:.1f}% | VRAM: {s.vram_used_gib:.1f}/{s.vram_total_gib:.0f} GiB ({vram_pct:.0f}%) | "
                f"Temp: {s.temp_c:.0f}°C | Xid(24h): {s.xid_errors_24h}"
            )
            lines.append(f"  -> Ação recomendada: {rec}")
            if savings > 0:
                lines.append(f"  -> Economia estimada: ~${savings:,.0f}/mês")

    pct_savings = (total_savings / total_monthly * 100.0) if total_monthly else 0.0
    if as_markdown:
        lines.append(
            f"\n**Resumo Executivo:** Custo base estimado `${total_monthly:,.0f}/mês` | "
            f"Potencial de otimização FinOps: **`${total_savings:,.0f}/mês` ({pct_savings:.1f}%)**."
        )
    else:
        lines.append("\n" + "-" * 108)
        lines.append(
            f"  RESUMO: Custo mensal estimado: ${total_monthly:,.0f} | "
            f"Potencial de economia FinOps: ${total_savings:,.0f}/mês ({pct_savings:.1f}%)"
        )
        lines.append("=" * 108)

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Auditor FinOps & SRE para GPUs NVIDIA no AKS.")
    parser.add_argument("--demo", action="store_true", help="Executa com dados simulados realistas.")
    parser.add_argument("--prometheus-url", help="URL base do Prometheus / Azure Managed Prometheus.")
    parser.add_argument("--bearer-token", help="Token Bearer opcional (ex.: Azure AD / Entra ID).")
    parser.add_argument("--default-sku", default="Standard_NC24ads_A100_v4", help="SKU fallback para estimativa.")
    parser.add_argument("--markdown", action="store_true", help="Imprime saída em formato tabela Markdown.")
    args = parser.parse_args()

    if args.demo or not args.prometheus_url:
        snapshots = load_demo_snapshots()
    else:
        snapshots = fetch_live_snapshots(args.prometheus_url, args.bearer_token, args.default_sku)

    print(render_report(snapshots, as_markdown=args.markdown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
