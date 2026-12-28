# Post de Divulgação — LinkedIn (Edição #04)

## Versão PT-BR (pronta para colar e adicionar @mentions no LinkedIn)

O que realmente separa uma demo de agente de IA de um sistema em produção no Azure?

Nas últimas semanas, coloquei no ar um projeto aberto real no Microsoft Azure (o Portal Movimento Brasil Conhece) e aproveitei para construir e validar ao vivo um Control Plane Multi-Agente no Microsoft Foundry com foco obsessivo em segurança, governança e FinOps.

O resultado virou a Edição #04 da newsletter Azure & NVIDIA AI Engineering!

O que você vai ver na prática (com Bicep, Python e outputs reais de produção):

1. Separação estrita de planos: Data Plane público 100% Read-Only (Azure Static Web Apps + Container Apps scale-to-zero com 15 tools MCP) isolado de um Control Plane privado com ingress interno (external: false) e 17 tools operacionais.
2. Zero API keys hardcoded: 12 role assignments RBAC de menor privilégio via Managed Identity e Entra ID (inclusive levando um HTTP 403 no App Configuration com disableLocalAuth: true que provou que o Zero-Trust funcionou na prática).
3. Governança determinística em código (nunca no prompt): RBAC por especialista + matriz de risco contextual (Tier 0 / Tier 1 / Tier 2 fail-closed) + pausa durável Human-in-the-Loop (HITL) com plano de rollback, idempotência e auditoria append-only com SHA-256.
4. Model tiering + FinOps real: 6 agentes versionados registrados ao vivo no Microsoft Foundry (gpt-4.1 no supervisor e editorial; gpt-4.1-mini nos 4 especialistas operacionais), rodando com gasto real medido no Azure Budget de R$ 8,16 no mês.
5. 4 lições reais de deploy: como resolver o RequestConflict de paralelismo no Bicep do Foundry, a mudança de create_agent para create_version no SDK azure-ai-projects 2.12 e como lidar com cold start de Container Apps scale-to-zero em probes de observabilidade.

Leia a Edição #04 completa no Hashnode:
<INSERIR_LINK_HASHNODE_ED04>

Leia na Newsletter aqui no LinkedIn:
https://www.linkedin.com/newsletters/azure-nvidia-ai-engineering-7534813328578076672/

Blueprint executável e código no GitHub:
https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/foundry-control-plane-hitl

Projeto aberto completo em produção:
https://github.com/ReiJr/brasil-economia

Dica de @mentions ao postar: @Microsoft Azure @Microsoft Brasil

#AzureAI #MicrosoftFoundry #MCP #AIAgents #FinOps #PlatformEngineering #DevOps #SRE #ZeroTrust #OpenSource
