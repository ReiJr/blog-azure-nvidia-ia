# Blueprint de Contribuição Open Source (PRs Oficiais — MVP Track)

Este documento mapeia **exatamente quais partes dos exemplos desta Edição #03** podem ser aproveitadas para abrir Pull Requests reais e úteis em repositórios oficiais da **Microsoft**, **CNCF (KAITO)** e **NVIDIA** — gerando impacto técnico direto para a comunidade e evidências fortes para o **Microsoft MVP**.

---

## PR #1 — `kaito-project/kaito` (CNCF Sandbox / Microsoft AKS AI Toolchain)

- **Repositório:** `https://github.com/kaito-project/kaito`
- **Lacuna identificada:** Os exemplos de `Workspace` mostram como subir o modelo rapidamente, mas há pouco material pronto mostrando **observabilidade DCGM + regras PromQL de FinOps (detecção de GPU ociosa / pressão de VRAM)** integradas ao **Azure Monitor Managed Service for Prometheus**.
- **O que aproveitar deste diretório:**
  - `01-kaito/workspace-custom-vllm-tuning.yaml` (tuning de `gpu-memory-utilization` e `enable-prefix-caching`)
  - `03-observability-finops/ama-metrics-dcgm-configmap.yaml`
  - `03-observability-finops/prometheus-gpu-finops-alerts.yaml`
- **Caminho alvo sugerido no repo oficial:** `examples/inference/aks-dcgm-finops-monitoring/` (ou seção dedicada em `docs/`).
- **Título sugerido do PR:** `docs(examples): add AKS DCGM observability & FinOps Prometheus alert rules for KAITO inference workspaces`
- **Checklist antes de abrir o PR:**
  - [ ] Abrir uma Issue curta antes propondo o exemplo (`Feature/Doc proposal`) para validar o encaixe com os mantenedores.
  - [ ] Traduzir comentários do YAML e README do exemplo para inglês claro e objetivo.
  - [ ] Assinar os commits com DCO (`git commit -s`, exigência padrão CNCF).
  - [ ] Validar sintaxe YAML (`kubectl apply --dry-run=client`) e testar em cluster real ou Kind.

---

## PR #2 — `MicrosoftDocs/azure-docs` (Microsoft Learn)

- **Repositório:** `https://github.com/MicrosoftDocs/azure-docs`
- **Páginas candidatas (alto tráfego):**
  1. `articles/aks/gpu-monitoring.md` (*Monitor GPU workloads with Azure Managed Prometheus*) — adicionar exemplos práticos de **queries PromQL prontas** (taxa de VRAM `FB_USED / (FB_USED + FB_FREE)`, detecção de `Xid errors` e alerta de GPU ociosa).
  2. `articles/aks/ai-toolchain-operator.md` ou `articles/aks/use-nvidia-gpu-operator.md` — adicionar uma nota/tabela de decisão clara alertando sobre o uso obrigatório de `--gpu-driver none` quando o time opta pelo **NVIDIA GPU Operator** em vez dos drivers gerenciados pelo AKS (um dos erros mais comuns de troubleshooting em produção).
- **Título sugerido do PR:** `AKS GPU Monitoring: add practical PromQL queries for VRAM utilization, idle GPU detection, and Xid errors`
- **Por que vale ouro para o MVP:** PRs aceitos no `MicrosoftDocs/azure-docs` ficam vinculados publicamente ao seu perfil GitHub no topo da documentação oficial da Microsoft Learn.

---

## PR #3 — `NVIDIA/OpenShell-Research` (continuidade da Edição #02)

- **Repositório:** `https://github.com/NVIDIA/OpenShell-Research`
- **O que contribuir:** Novo exemplo em `use-case-examples/microsoft-foundry-nemotron-aks/` combinando o código da **Edição #02** (`examples/openshell_nemotron_foundry.py`) com a política de egress default-deny para Microsoft Foundry e instruções de execução sobre AKS.
- **Diferencial:** Conecta diretamente os times de produto da **NVIDIA** e da **Microsoft** em um único PR público.

---

## Ordem Recomendada para Dezembro/2026

1. **Semana 2/Dez (agora):** Publicar Edição #03 + abrir a Issue/PR de docs no **`MicrosoftDocs/azure-docs`** (mais rápido de revisar e mergear!).
2. **Semana 3/Dez:** Publicar Edição #04 (*BYO-AKS Hosted Agents + Agent Sandbox Kata*) + abrir a Issue/PR no **`kaito-project/kaito`**.
3. **Semana 4/Dez:** Submeter o exemplo **`use-case-examples`** no **`NVIDIA/OpenShell-Research`** e consolidar o **MVP Activity Log** do trimestre.
