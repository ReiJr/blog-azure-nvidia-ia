# AKS + KAITO vs. NVIDIA GPU Operator — Exemplos Práticos & FinOps

Este diretório reúne os manifestos Kubernetes, regras Prometheus/DCGM, automação KEDA e o auditor FinOps em Python usados na **Edição #03** da série **Azure & NVIDIA AI Engineering**.

Os exemplos foram desenhados para cobrir **5 situações reais de produção** no **Azure Kubernetes Service (AKS)** e estruturados de forma modular para facilitar futuras contribuições (Pull Requests) em projetos oficiais da comunidade (`kaito-project/kaito`, `MicrosoftDocs/azure-docs` e `NVIDIA/gpu-operator`).

---

## Estrutura do Laboratório

```text
examples/aks-gpu-kaito-vs-operator/
├── README.md                                        # Este guia prático
├── PR_CONTRIBUTION_BLUEPRINT.md                     # Plano de PRs para Microsoft / CNCF KAITO / NVIDIA
├── 01-kaito/
│   ├── workspace-phi4-mini.yaml                     # Deploy declarativo de LLM via KAITO Workspace (vLLM)
│   └── workspace-custom-vllm-tuning.yaml            # Tuning vLLM (prefix caching, max-model-len, VRAM)
├── 02-gpu-operator/
│   ├── time-slicing-config.yaml                     # Compartilhamento Time-Slicing (dev/QA/bursty) + Pod demo
│   └── mig-mixed-workload-example.yaml              # Isolamento físico MIG (A100/H100 multi-tenant)
├── 03-observability-finops/
│   ├── ama-metrics-dcgm-configmap.yaml              # Scrape DCGM no Azure Managed Prometheus (kube-system)
│   ├── prometheus-gpu-finops-alerts.yaml            # Alertas SRE/FinOps (Idle GPU, VRAM OOM, Temp, Xid)
│   ├── grafana-aks-gpu-finops-dashboard.json        # Dashboard importável no Azure Managed Grafana (FinOps + MIG)
│   └── keda-scale-to-zero-gpu.yaml                  # Scale-to-zero de inferência HTTP com KEDA
└── 04-finops-calculator/
    └── gpu_finops_audit.py                          # Auditor CLI de utilização/desperdício de GPU (Demo ou Prometheus real)
```

---

## Pré-requisitos

- Azure CLI (`az` >= 2.65) e `kubectl` + `helm`
- Cluster AKS (com **Azure Monitor Managed Service for Prometheus** habilitado para a parte de observabilidade)
- Python 3.10+ (apenas biblioteca padrão; `requests` opcional para consulta direta ao Prometheus)

---

## Cenário 1 — Subir um LLM Open-Weight em minutos com KAITO (AI Toolchain Operator)

Habilite o add-on gerenciado do KAITO no AKS:

```bash
az aks update \
  --resource-group rg-ai-platform \
  --name aks-ai-prod \
  --enable-ai-toolchain-operator
```

Aplique o `Workspace` padrão ou o com tuning de vLLM:

```bash
kubectl apply -f 01-kaito/workspace-phi4-mini.yaml
kubectl get workspace -w
```

Para testar a API compatível com OpenAI exposta pelo serviço criado pelo KAITO:

```bash
kubectl port-forward svc/workspace-phi-4-mini 8000:80
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "phi-4-mini-instruct",
    "messages": [{"role": "user", "content": "Explique MIG vs Time-Slicing em 3 tópicos."}],
    "max_tokens": 180
  }'
```

---

## Cenário 2 — Controle Total com NVIDIA GPU Operator (`--gpu-driver none`)

> **Regra de ouro no AKS:** se você for usar o **NVIDIA GPU Operator** para gerenciar drivers, Time-Slicing ou perfis MIG dinâmicos, **sempre crie o node pool com `--gpu-driver none`** para evitar conflito entre os drivers pré-instalados do AKS e o daemonset do GPU Operator.

```bash
# 1. Node pool GPU sem driver gerenciado pelo AKS
az aks nodepool add \
  --resource-group rg-ai-platform \
  --cluster-name aks-ai-prod \
  --name gput4dev \
  --node-count 1 \
  --node-vm-size Standard_NC4as_T4_v3 \
  --node-taints sku=gpu:NoSchedule \
  --gpu-driver none

# 2. Instalar NVIDIA GPU Operator via Helm
helm repo add nvidia https://helm.ngc.nvidia.com/nvidia
helm repo update

helm install gpu-operator nvidia/gpu-operator \
  --namespace gpu-operator \
  --create-namespace \
  --wait
```

### 2A. Habilitar Time-Slicing (Dev / Homolog / Cargas leves)

```bash
kubectl apply -f 02-gpu-operator/time-slicing-config.yaml

kubectl patch clusterpolicies.nvidia.com/cluster-policy \
  --type merge \
  -p '{"spec": {"devicePlugin": {"config": {"name": "time-slicing-config", "default": "any"}}}}'

# Confirme que o nó agora anuncia 4 GPUs virtuais por GPU física:
kubectl describe node -l agentpool=gput4dev | grep -A 5 "Allocatable:"
```

### 2B. Habilitar MIG Mixed em A100/H100 (Produção Multi-Tenant)

```bash
# Exemplo: aplicar estratégia MIG mixed no nó A100/H100
kubectl label nodes <nome-do-no-a100> nvidia.com/mig.config=all-balanced --overwrite
kubectl apply -f 02-gpu-operator/mig-mixed-workload-example.yaml
```

---

## Cenário 3 — Observabilidade DCGM + Azure Managed Prometheus + Alertas FinOps

Habilite a coleta automática do `dcgm-exporter` pelo agente do **Azure Monitor (`ama-metrics`)**:

```bash
kubectl apply -f 03-observability-finops/ama-metrics-dcgm-configmap.yaml
kubectl apply -f 03-observability-finops/prometheus-gpu-finops-alerts.yaml
```

Principais métricas coletadas para governança SRE + FinOps:
- `DCGM_FI_DEV_GPU_UTIL` — percentual de tempo executando kernels na GPU
- `DCGM_FI_DEV_FB_USED` / `DCGM_FI_DEV_FB_FREE` — VRAM alocada vs. livre (MiB)
- `DCGM_FI_DEV_GPU_TEMP` — temperatura da GPU (°C)
- `DCGM_FI_DEV_POWER_USAGE` — consumo de energia (Watts)
- `DCGM_FI_DEV_XID_ERRORS` — erros críticos de hardware/driver NVIDIA

---

## Cenário 4 — Auditoria FinOps Local (sem precisar provisionar GPU para testar!)

Rode o auditor em modo simulado (com dados realistas de 4 pools de GPU no AKS):

```bash
python 04-finops-calculator/gpu_finops_audit.py --demo
```

Ou conecte-o ao seu endpoint Prometheus / Azure Managed Prometheus real:

```bash
python 04-finops-calculator/gpu_finops_audit.py \
  --prometheus-url "https://<seu-workspace>.prometheus.monitor.azure.com" \
  --bearer-token "$AZURE_PROM_TOKEN"
```

---

## Referências Oficiais

- [KAITO — Kubernetes AI Toolchain Operator (CNCF)](https://github.com/kaito-project/kaito)
- [AKS — Deploy AI models with the AI toolchain operator add-on](https://learn.microsoft.com/en-us/azure/aks/ai-toolchain-operator)
- [AKS — Use GPUs on Azure Kubernetes Service](https://learn.microsoft.com/en-us/azure/aks/gpu-cluster)
- [Azure Monitor — Configure Prometheus metrics scraping (`ama-metrics-settings-configmap` / DCGM)](https://learn.microsoft.com/en-us/azure/azure-monitor/containers/prometheus-metrics-scrape-configuration)
- [AKS — Create a Multi-Instance GPU (MIG) node pool](https://learn.microsoft.com/en-us/azure/aks/gpu-multi-instance)
- [NVIDIA GPU Operator Documentation](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/index.html)
- [NVIDIA DCGM Exporter](https://github.com/NVIDIA/dcgm-exporter)
