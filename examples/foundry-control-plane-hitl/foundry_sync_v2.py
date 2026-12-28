"""Exemplo testado de sincronização de agentes no Microsoft Foundry usando azure-ai-projects >= 2.12.

Autenticação 100% via Entra ID (DefaultAzureCredential) com role 'Foundry User' — zero API keys.
"""

from __future__ import annotations

import argparse
import json
import os

AGENTS = [
    ("mbc-commander", "gpt-4.1", "Supervisor & Policy Router"),
    ("obs-sentinel", "gpt-4.1-mini", "Observability, SRE & FinOps (Read-Only)"),
    ("editorial-director", "gpt-4.1", "Editorial & Social Governance"),
    ("release-captain", "gpt-4.1-mini", "CI/CD, Deploys & Rollback"),
    ("topics-orchestrator", "gpt-4.1-mini", "Pipelines & Plug-and-Play Pillars"),
    ("feature-governor", "gpt-4.1-mini", "Feature Flags (Azure App Configuration)"),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Provisiona no Microsoft Foundry real.")
    args = parser.parse_args()

    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT", "").strip()
    if not args.apply or not endpoint:
        print(json.dumps({"mode": "dry_run", "endpoint": endpoint or "<set AZURE_AI_PROJECT_ENDPOINT>", "agents": AGENTS}, indent=2))
        return

    from azure.ai.projects import AIProjectClient
    from azure.ai.projects.models import PromptAgentDefinition
    from azure.identity import DefaultAzureCredential

    client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())
    results = []
    for name, model, role in AGENTS:
        created = client.agents.create_version(
            agent_name=name,
            definition=PromptAgentDefinition(
                model=model,
                instructions=f"Você é {name} ({role}). Respeite RBAC e HITL Tier 2.",
            ),
            description=role,
        )
        results.append({"name": name, "id": created.id, "version": created.version, "model": model})

    print(json.dumps({"mode": "provisioned_in_foundry", "endpoint": endpoint, "agents": results}, indent=2))


if __name__ == "__main__":
    main()
