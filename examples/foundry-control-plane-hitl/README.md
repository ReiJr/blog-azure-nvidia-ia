# Blueprint: Agentic Control Plane no Microsoft Foundry (HITL + MCP Privado + Zero API Keys)

Este laboratório reproduzível extrai e generaliza os blocos centrais validados em produção no **Portal Movimento Brasil Conhece** ([ReiJr/brasil-economia](https://github.com/ReiJr/brasil-economia) · [brasilconhece.com.br](https://brasilconhece.com.br/)), acompanhando a **Edição #04** da série **Azure & NVIDIA AI Engineering**.

## O que tem nesta pasta
- `risk_matrix_hitl_demo.py`: motor determinístico **Tier 0 / Tier 1 / Tier 2 (fail-closed)** + **RBAC por especialista** + fluxo durável de pausa/aprovação **Human-in-the-Loop (HITL)** + auditoria append-only com hash **SHA-256** (zero dependências externas).
- `foundry_sync_v2.py`: exemplo mínimo e testado usando o SDK **`azure-ai-projects >= 2.12`** (`client.agents.create_version` + `PromptAgentDefinition` + `DefaultAzureCredential`, sem nenhuma API key hardcoded).
- `foundry_control_plane_pattern.bicep`: recorte de referência mostrando a serialização obrigatória (`dependsOn: [foundryProject]`) que evita `RequestConflict` no `Microsoft.CognitiveServices/accounts` + Container Apps com `ingress.external: false` + App Configuration Free Tier (`disableLocalAuth: true`).

## Executar o laboratório local (sem credenciais Azure)
```bash
python examples/foundry-control-plane-hitl/risk_matrix_hitl_demo.py
```

## Sincronizar agentes no Microsoft Foundry v2 (Entra ID RBAC)
```bash
pip install azure-ai-projects azure-identity
az login
export AZURE_AI_PROJECT_ENDPOINT="https://<foundry>.services.ai.azure.com/api/projects/<project>"
python examples/foundry-control-plane-hitl/foundry_sync_v2.py --apply
```
