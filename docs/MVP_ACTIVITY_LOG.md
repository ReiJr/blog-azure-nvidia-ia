# Microsoft MVP & Community Impact Activity Log (2026–2027)

Registro contínuo de contribuições públicas, gratuitas e mensuráveis para a comunidade **Microsoft Azure AI**, **Kubernetes / CNCF (AKS & KAITO)** e **NVIDIA AI** (janela móvel de 12 meses).

---

## 1. Open Source Contributions (Upstream PRs & Issues)

| Data | Repositório | Tipo | Link | Status | Impacto Técnico |
| :--- | :--- | :--- | :--- | :---: | :--- |
| 2026-12-28 | `Azure/awesome-azd` (Microsoft Official) | Pull Request | [Azure/awesome-azd#1170](https://github.com/Azure/awesome-azd/pull/1170) | **MERGED** (29/12/2026) | Submissão oficial do template comunitário `ReiJr/azd-aks-kaito-finops-starter` (AKS + KAITO + Managed Prometheus DCGM + Managed Grafana FinOps + `Grafana Admin` RBAC automático) ao catálogo oficial **Microsoft Awesome AZD**. Validado pelo QA da Microsoft (`@ChenxiJiang333`) e mergeado por `@hemarina` em <24h. |
| 2026-12-28 | `microsoft/skills` (Microsoft Official) | Pull Request | [microsoft/skills#556](https://github.com/microsoft/skills/pull/556) | OPEN (`license/cla` PASS) | Correção cirúrgica dos 2 links relativos restantes da Issue `#464` (`skill-creator/SKILL.md` e `wiki-onboarding/SKILL.md`) e do link quebrado do workflow Vally em `README.md` (`run-vally-evaluations.yml`), sem colisão com `#504`/`#527`. |
| 2026-12-28 | `microsoft/skills` (Microsoft Official) | Pull Request | [microsoft/skills#555](https://github.com/microsoft/skills/pull/555) | OPEN (`license/cla` PASS) | Fix técnico real na skill oficial de KQL (Fixes `#454`): corrigiu inversão dos argumentos `MaxDistanceFromFirst`/`MaxDistanceBetweenNeighbors` em `row_window_session()` e erro semântico `SEM0034` (`Duplicate column name: SessionStart`), validado ao vivo no Azure Monitor Log Analytics. |
| 2026-12-12 | `NVIDIA/skills` | Pull Request | [NVIDIA/skills#1103](https://github.com/NVIDIA/skills/pull/1103) | **MERGED** (14/12/2026) | Primeiro suporte documentado e testado (`skills v1.10.1`) de **Gemini CLI** e **Google Antigravity** no catálogo oficial da NVIDIA (`README.md` + `docs/advanced-install.mdx`). Aprovado por `@mosheabr`. |
| 2026-12-12 | `NVIDIA/skills` | Feature Request / RFC | [NVIDIA/skills#1104](https://github.com/NVIDIA/skills/issues/1104) | OPEN | Proposta técnica para adicionar geração de manifestos de plugin para **Google Antigravity (`plugin.json`)** e **Gemini CLI (`gemini-extension.json`)** em `.github/scripts/build-plugins.py`. |
| 2026-12-11 | `kaito-project/kaito-cookbook` (CNCF / Microsoft AKS) | Issue + Pull Request | [Issue #14](https://github.com/kaito-project/kaito-cookbook/issues/14) / [PR #15](https://github.com/kaito-project/kaito-cookbook/pull/15) | OPEN | Receita end-to-end de **Observabilidade DCGM + Azure Managed Prometheus + Grafana + vLLM KV-Cache + FinOps CLI** para Workspaces KAITO no AKS (iterada com peer-review real da comunidade). |

---

## 2. Open Source Repositories Maintained

| Data | Repositório | Licença | Link | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-27 | `ReiJr/brasil-economia` (Portal MBC) | MIT / CC BY 4.0 | [github.com/ReiJr/brasil-economia](https://github.com/ReiJr/brasil-economia) | **Portal Movimento Brasil Conhece** ([brasilconhece.com.br](https://brasilconhece.com.br/)) em produção no **Microsoft Azure** (Bicep FinOps-first ~US$ 10–35/mês): Data Plane público (Static Web Apps + Container Apps scale-to-zero + MCP Server read-only `/mcp`), Control Plane multi-agente privado no **Microsoft Foundry** (`gpt-4.1` / `gpt-4.1-mini` + HITL Tier 0/1/2 + RBAC Managed Identity + App Configuration Free + OTel/App Insights) e simulações macro em GPU NVIDIA L4. |
| 2026-12-15 | `ReiJr/azure-gpu-finops-mcp` | Apache 2.0 | [github.com/ReiJr/azure-gpu-finops-mcp](https://github.com/ReiJr/azure-gpu-finops-mcp) | **MCP Server** em Python (`mcp` 2.x/1.x) consultando a **Microsoft Azure Retail Prices API** ao vivo (PayG vs. Spot), auditando telemetria DCGM + vLLM KV-Cache e gerando manifestos AKS/KAITO/MIG/Time-Slicing. Pré-conectado ao `ReiJr/azure-nvidia-ai-skills`. |
| 2026-12-15 | `ReiJr/azd-aks-kaito-finops-starter` | MIT | [github.com/ReiJr/azd-aks-kaito-finops-starter](https://github.com/ReiJr/azd-aks-kaito-finops-starter) | **Template oficial Azure Developer CLI (`azd`)** com Bicep modular (AKS + KAITO AI Toolchain Operator + Azure Monitor Managed Prometheus + Azure Managed Grafana + DCGM keep-list + Grafana FinOps JSON), submetido ao catálogo oficial em [Azure/awesome-azd#1170](https://github.com/Azure/awesome-azd/pull/1170). |
| 2026-12-12 | `ReiJr/azure-nvidia-ai-skills` | Apache 2.0 | [github.com/ReiJr/azure-nvidia-ai-skills](https://github.com/ReiJr/azure-nvidia-ai-skills) | Primeiro pacote aberto de **Agent Skills (`agentskills.io`) & Cross-Agent Plugin** unindo **Microsoft Azure AI + NVIDIA** (`aks-nvidia-gpu-finops`, `foundry-nvidia-nim`, `aks-agent-zero-trust`), compatível com Google Antigravity, Gemini CLI, GitHub Copilot, Claude Code, Cursor e Codex. |
| 2026-12-04 | `ReiJr/blog-azure-nvidia-ia` | MIT / Open | [github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia) | Repositório aberto da série **Azure & NVIDIA AI Engineering** com código Python, manifestos Kubernetes/KAITO/KEDA/Prometheus, JSONs de Grafana, diagramas arquiteturais e automação de backup RSS via GitHub Actions. |

---

## 3. Technical Articles & Newsletter Editions

- **Blog Hashnode:** [azure-nvidia-ai.hashnode.dev](https://azure-nvidia-ai.hashnode.dev/)
- **LinkedIn Newsletter:** [Azure & NVIDIA AI Engineering](https://www.linkedin.com/newsletters/azure-nvidia-ai-engineering-7534813328578076672/) *(167+ assinantes na 1ª semana)*

| Edição | Data | Idioma | Tema | Links | Status |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **#00** | 2026-12-05 | PT-BR | Hello, World! NVIDIA NIM no Azure AI Foundry | [Hashnode](https://azure-nvidia-ai.hashnode.dev/) / [GitHub](../posts/00-hello-world-azure-ai-nvidia-nim.md) | Published |
| **#01** | 2026-12-07 | PT-BR | Microsoft Foundry na Prática: Hosted Agents, Serverless vs. Own AKS e Azure Catalyst | [Hashnode](https://azure-nvidia-ai.hashnode.dev/microsoft-foundry-na-pr-tica-da-plataforma-aos-hosted-agents-serverless-vs-aks-e-o-potencial-do-azure-catalyst) / [LinkedIn](https://www.linkedin.com/pulse/microsoft-foundry-na-pr%25C3%25A1tica-da-plataforma-aos-hosted-reinaldo-inacio-utlqf/) | Published |
| **#02** | 2026-12-09 | PT-BR | NVIDIA OpenShell, Sentry e Nemotron no Microsoft Foundry (Zero-Trust Agents) | [Hashnode](https://azure-nvidia-ai.hashnode.dev/nvidia-openshell-e-nemotron-no-microsoft-foundry-seguran-a-zero-trust-para-agentes-aut-nomos-em-produ-o) / [GitHub](../posts/02-nvidia-openshell-nemotron-azure-foundry.md) | Published (Hashnode) |
| **Special #01** | 2026-12-13 | EN | Building Open Agent Skills for Microsoft Azure AI + NVIDIA (Antigravity, Gemini CLI & Demos) | [LinkedIn](https://lnkd.in/p/dkWWGU-9) / [GitHub](../posts/extra-01-azure-nvidia-agent-skills-antigravity-gemini.md) | Published (LinkedIn) |
| **#03** | 2026-12-15 | PT-BR | AKS + KAITO vs. NVIDIA GPU Operator: FinOps, MIG/Time-Slicing & DCGM/Grafana | [Hashnode](https://azure-nvidia-ai.hashnode.dev/aks-kaito-vs-nvidia-gpu-operator-finops-de-gpus-mig-time-slicing-e-observabilidade-dcgm-na-pr-tica) / [GitHub](../posts/03-aks-kaito-vs-nvidia-gpu-operator-finops.md) | Published |
| **#04** | 2026-12-28 | PT-BR | Control Plane Multi-Agente no Microsoft Foundry com MCP Privado, HITL, Zero API Keys e FinOps (~R$ 15/mês) | [Hashnode](https://azure-nvidia-ai.hashnode.dev/foundry-control-plane-multiagente-mcp-privado-hitl-finops) / [GitHub](../posts/04-foundry-control-plane-multiagente-mcp-hitl-finops.md) | Published |
| **Special #02** | 2027-01-04 | EN | Sub-20ms Agent Routing & Guardrails: NVIDIA Nemotron 3.5 Decision + Microsoft Foundry | [GitHub](../posts/extra-02-nemotron-3-5-decision-routing-microsoft-foundry.md) / [Lab](../examples/nemotron-decision-foundry-router/) | Draft (Scheduled 04/01) |

---

## 4. Speaking, Videos, Forums & Direct Microsoft Channels (Preencher ao longo de 2026–2027)

| Data | Categoria MVP | Canal / Evento | Link | Alcance / Métrica | Notas de Impacto |
| :--- | :--- | :--- | :--- | :---: | :--- |
| 2026-12 | Community / Mentoring | LinkedIn (ajuda técnica à comunidade) | [Post / Iniciativa](https://lnkd.in/p/dP7qxTzN) | Em acompanhamento | Orientação técnica aberta em Cloud, SRE, DevOps e IA. |

---

## 5. Próximas Metas Prioritárias (Plano MVP — Dez/2026 a Mar/2027)

### Alta Alavanca Técnica (Open Source Microsoft + Azure)
- [x] Publicar Edição #03 (AKS + KAITO vs. GPU Operator) no GitHub, Hashnode, LinkedIn e Instagram.
- [x] **Construir `ReiJr/azure-gpu-finops-mcp`** (MCP Server em Python consultando a **Azure Retail Prices API** ao vivo + auditoria DCGM/vLLM + gerador de manifestos AKS/KAITO/MIG).
- [x] **Criar template `azd` (`azd-aks-kaito-finops-starter`)** com Bicep + `azure.yaml` + Grafana FinOps (pronto para submeter PR oficial ao catálogo **`Azure/awesome-azd`**).
- [x] Publicar Edição #04 (**Control Plane Multi-Agente no Microsoft Foundry + MCP Privado + HITL + FinOps**) em produção real no Azure.
- [x] Contribuir com PRs em repositórios oficiais da Microsoft ([microsoft/skills#555](https://github.com/microsoft/skills/pull/555), [microsoft/skills#556](https://github.com/microsoft/skills/pull/556)).
- [x] Submeter PR oficial de `ReiJr/azd-aks-kaito-finops-starter` em `Azure/awesome-azd` ([Azure/awesome-azd#1170](https://github.com/Azure/awesome-azd/pull/1170)).
- [ ] Publicar Edição #05 (**BYO-AKS Hosted Agents + Agent Sandbox Kata** vs. Container Apps).

### Diversificação de Categorias MVP (Comunidade, Vídeos & Indicação)
- [ ] Responder **2 perguntas técnicas/semana** no **Microsoft Q&A / Tech Community** (tags AKS e Microsoft Foundry).
- [ ] Gravar **2 demos práticas curtas (5–10 min)** no YouTube (ex.: Agent Skills + MCP Azure GPU FinOps ao vivo).
- [ ] Submeter **1 CFP** para meetup/evento comunitário de Azure/CNCF (ex.: Azure User Group Brasil / Global Azure 2027).
- [x] Montar vitrine consolidada no **GitHub Profile README (`ReiJr/ReiJr`)** com sync automático do Hashnode RSS e links oficiais.
- [ ] Conectar-se ativamente com MVPs de Azure / AI Platform no Brasil (Microsoft Reactor SP, Global Azure Brasil, Microsoft Q&A).
