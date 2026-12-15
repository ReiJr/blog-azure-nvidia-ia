# Microsoft MVP & Community Impact Activity Log (2026–2027)

Registro contínuo de contribuições públicas, gratuitas e mensuráveis para a comunidade **Microsoft Azure AI**, **Kubernetes / CNCF (AKS & KAITO)** e **NVIDIA AI** (janela móvel de 12 meses).

---

## 1. Open Source Contributions (Upstream PRs & Issues)

| Data | Repositório | Tipo | Link | Status | Impacto Técnico |
| :--- | :--- | :--- | :--- | :---: | :--- |
| 2026-12-12 | `NVIDIA/skills` | Pull Request | [NVIDIA/skills#1103](https://github.com/NVIDIA/skills/pull/1103) | **MERGED** (14/12/2026) | Primeiro suporte documentado e testado (`skills v1.10.1`) de **Gemini CLI** e **Google Antigravity** no catálogo oficial da NVIDIA (`README.md` + `docs/advanced-install.mdx`). Aprovado por `@mosheabr`. |
| 2026-12-12 | `NVIDIA/skills` | Feature Request / RFC | [NVIDIA/skills#1104](https://github.com/NVIDIA/skills/issues/1104) | OPEN | Proposta técnica para adicionar geração de manifestos de plugin para **Google Antigravity (`plugin.json`)** e **Gemini CLI (`gemini-extension.json`)** em `.github/scripts/build-plugins.py`. |
| 2026-12-11 | `kaito-project/kaito-cookbook` (CNCF / Microsoft AKS) | Issue + Pull Request | [Issue #14](https://github.com/kaito-project/kaito-cookbook/issues/14) / [PR #15](https://github.com/kaito-project/kaito-cookbook/pull/15) | OPEN | Receita end-to-end de **Observabilidade DCGM + Azure Managed Prometheus + Grafana + vLLM KV-Cache + FinOps CLI** para Workspaces KAITO no AKS (iterada com peer-review real da comunidade). |

---

## 2. Open Source Repositories Maintained

| Data | Repositório | Licença | Link | Descrição |
| :--- | :--- | :--- | :--- | :--- |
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
| **#03** | 2026-12-15/16 | PT-BR | AKS + KAITO vs. NVIDIA GPU Operator: FinOps, MIG/Time-Slicing & DCGM/Grafana | [GitHub](../posts/03-aks-kaito-vs-nvidia-gpu-operator-finops.md) | Draft Ready |

---

## 4. Próximas Metas (Checklist MVP)
- [ ] Publicar Edição #03 (AKS + KAITO vs. GPU Operator) e Edição #04 (BYO-AKS Hosted Agents + Agent Sandbox Kata).
- [ ] Contribuir com PR/Issue em repositórios oficiais de Agent Skills da Microsoft (`microsoft/skills` ou `MicrosoftDocs/Agent-Skills`).
- [ ] Evoluir `gpu_finops_audit.py` para MCP Server open-source (`azure-gpu-finops-mcp`) com Azure Retail Prices API.
- [ ] Submeter template `azd` (`Azure Developer CLI`) para o diretório oficial `awesome-azd`.
- [ ] Responder perguntas técnicas no Microsoft Q&A / Tech Community e submeter 1 palestra/workshop comunitário.
