"""Blueprint minimalista e executável: RBAC por agente + Risk Matrix (Tier 0/1/2) + HITL durável.

Extraído do Control Plane em produção do Movimento Brasil Conhece (ReiJr/brasil-economia).
Regra de ouro: nunca delegue ao prompt do LLM a decisão de exigir aprovação humana.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class RiskTier(str, Enum):
    TIER_0_READ_ONLY = "tier_0_read_only"
    TIER_1_REVERSIBLE = "tier_1_reversible"
    TIER_2_PRODUCTION = "tier_2_production"


@dataclass(frozen=True)
class RiskAssessment:
    tier: RiskTier
    requires_hitl: bool
    reason: str
    rollback_hint: str


AGENT_ALLOWED_TOOLS: dict[str, frozenset[str]] = {
    "obs-sentinel": frozenset({"obs_portal_health", "obs_finops_budget", "obs_query_kql"}),
    "feature-governor": frozenset({"flags_list", "flags_get", "flags_set"}),
    "release-captain": frozenset({"cicd_list_aca_revisions", "cicd_rollback_revision"}),
}

READ_ONLY_TOOLS = frozenset({"obs_portal_health", "obs_finops_budget", "obs_query_kql", "flags_list", "flags_get", "cicd_list_aca_revisions"})


def classify_action(tool_name: str, payload: dict[str, Any] | None = None) -> RiskAssessment:
    args = payload or {}
    if tool_name in READ_ONLY_TOOLS:
        return RiskAssessment(RiskTier.TIER_0_READ_ONLY, False, "Leitura/auditoria sem mutação.", "N/A")

    if tool_name == "flags_set":
        flag_key = str(args.get("flag_key", ""))
        rollout_pct = int(args.get("rollout_pct", 100))
        beta_only = bool(args.get("beta_only", False))
        is_critical = flag_key.startswith(("pillar.", "ops.editorial_auto_social", "ai."))
        if beta_only and rollout_pct == 0 and not is_critical:
            return RiskAssessment(
                RiskTier.TIER_1_REVERSIBLE,
                False,
                f"Flag '{flag_key}' restrita ao modo preview (?beta=1).",
                f"flags_set(flag_key='{flag_key}', enabled=False)",
            )
        return RiskAssessment(
            RiskTier.TIER_2_PRODUCTION,
            True,
            f"Mutação em produção na flag '{flag_key}' (rollout={rollout_pct}%).",
            f"Reverter '{flag_key}' no Azure App Configuration.",
        )

    # Fail-closed: toda tool desconhecida ou crítica de produção cai em Tier 2 HITL.
    return RiskAssessment(
        RiskTier.TIER_2_PRODUCTION,
        True,
        f"Tool '{tool_name}' exige aprovação humana explícita (fail-closed).",
        "Executar rollback na revisão anterior do Container App.",
    )


def payload_sha256(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


class DemoControlPlane:
    def __init__(self) -> None:
        self.pending: dict[str, dict[str, Any]] = {}
        self.audit: list[dict[str, Any]] = []

    def _log(self, agent: str, tool: str, tier: str, status: str, payload: dict[str, Any], actor: str) -> None:
        self.audit.append(
            {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "agent": agent,
                "tool": tool,
                "risk_tier": tier,
                "status": status,
                "actor_oid": actor,
                "payload_sha256": payload_sha256(payload),
            }
        )

    def submit(self, agent: str, tool: str, payload: dict[str, Any], actor_oid: str = "entra-user-oid") -> dict[str, Any]:
        if tool not in AGENT_ALLOWED_TOOLS.get(agent, frozenset()):
            self._log(agent, tool, "policy_violation", "denied_rbac", payload, actor_oid)
            return {"status": "denied_rbac", "error": f"Agente '{agent}' não pode chamar '{tool}'."}

        assessment = classify_action(tool, payload)
        action_id = f"act_{uuid.uuid4().hex[:10]}"
        if not assessment.requires_hitl:
            self._log(agent, tool, assessment.tier.value, "executed", payload, actor_oid)
            return {"status": "executed", "action_id": action_id, "risk_tier": assessment.tier.value}

        self.pending[action_id] = {
            "action_id": action_id,
            "agent": agent,
            "tool": tool,
            "payload": payload,
            "risk_tier": assessment.tier.value,
            "rollback_plan": assessment.rollback_hint,
            "status": "awaiting_approval",
            "idempotency_key": uuid.uuid4().hex,
        }
        self._log(agent, tool, assessment.tier.value, "awaiting_approval", payload, actor_oid)
        return self.pending[action_id]

    def approve(self, action_id: str, approver_oid: str) -> dict[str, Any]:
        item = self.pending.get(action_id)
        if not item:
            return {"status": "not_found"}
        if item["status"] != "awaiting_approval":
            return {"status": "already_resolved", "current_status": item["status"]}
        item["status"] = "executed"
        self._log(item["agent"], item["tool"], item["risk_tier"], "executed_after_hitl", item["payload"], approver_oid)
        return {"status": "executed", "action_id": action_id, "idempotency_key": item["idempotency_key"]}


if __name__ == "__main__":
    cp = DemoControlPlane()
    print("1) RBAC Denial (obs-sentinel -> flags_set):")
    print(json.dumps(cp.submit("obs-sentinel", "flags_set", {"flag_key": "ui.dark_mode", "enabled": True}), indent=2, ensure_ascii=False))

    print("\n2) Tier 1 Reversível (feature-governor -> beta_only):")
    print(json.dumps(cp.submit("feature-governor", "flags_set", {"flag_key": "ui.dark_mode", "enabled": True, "beta_only": True, "rollout_pct": 0}), indent=2, ensure_ascii=False))

    print("\n3) Tier 2 Produção (HITL Pause -> Approve -> Idempotency Replay):")
    paused = cp.submit("feature-governor", "flags_set", {"flag_key": "ui.dark_mode", "enabled": True, "rollout_pct": 100})
    print(json.dumps(paused, indent=2, ensure_ascii=False))
    print("   Aprovando:", json.dumps(cp.approve(paused["action_id"], "approver-entra-oid"), ensure_ascii=False))
    print("   Replay idempotente:", json.dumps(cp.approve(paused["action_id"], "approver-entra-oid"), ensure_ascii=False))
    print(f"\nTotal de eventos imutáveis gravados na auditoria: {len(cp.audit)}")
