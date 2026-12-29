---
title: "Do Lab à Produção no Azure: Control Plane Multi-Agente no Microsoft Foundry com MCP Privado, HITL, Zero API Keys e FinOps (~R$ 15/mês)"
slug: "foundry-control-plane-multiagente-mcp-privado-hitl-finops"
date: "Mon, 28 Dec 2026 21:51:58 GMT"
source_url: "https://azure-nvidia-ai.hashnode.dev/foundry-control-plane-multiagente-mcp-privado-hitl-finops"
tags: ["Azure", "Artificial Intelligence", "Devops", "Python", "finops"]
---

# Do Lab à Produção no Azure: Control Plane Multi-Agente no Microsoft Foundry com MCP Privado, HITL, Zero API Keys e FinOps (~R$ 15/mês)

## 1. O abismo entre uma demo de agente e operação real em produção

Construir um protótipo de agente que responde perguntas ou chama uma API em notebook leva uma tarde. Levar uma arquitetura multi-agente para **produção real**, operando serviços públicos sem vazar credenciais, sem estourar a fatura da cloud e sem deixar um LLM disparar mudanças irreversíveis sozinho, é outro esporte.

Nas discussões recentes da comunidade sobre o que realmente separa uma demo de um produto agentic em produção, três pontos aparecem o tempo todo:

1. **Isolamento de planos:** quem atende o usuário final não pode compartilhar credenciais nem superfície de rede com os agentes que alteram configuração, disparam pipelines ou fazem rollback.
2. **Human-in-the-Loop (HITL) determinístico em código:** nunca delegue ao prompt do modelo a decisão de parar e perguntar antes de uma escrita crítica. A trava precisa estar no código, antes da execução da tool, detalhando exatamente o que vai mudar e o plano de rollback.
3. **FinOps e Zero-Trust desde o primeiro Bicep:** rodar múltiplos agentes e servidores MCP com Managed Identity (zero API keys) e scale-to-zero, provando na fatura que governança não exige uma conta de milhares de dólares por mês.

Nesta **Edição #04** da série **Azure & NVIDIA AI Engineering**, em vez de um laboratório artificial, vamos dissecar um **sistema real em produção no Microsoft Azure**: a infraestrutura e o **Agentic Control Plane** do projeto aberto **Movimento Brasil Conhece** ([brasilconhece.com.br](https://brasilconhece.com.br/) · repositório [ReiJr/brasil-economia](https://github.com/ReiJr/brasil-economia)), provisionado via Bicep no resource group `rg-mbc-prod` com gasto real verificado em dezembro de 2026 de apenas **R$ 8,16** dentro de um teto mensal de R$ 50,00.

> Todo o blueprint simplificado e reproduzível desta edição está disponível em [`examples/foundry-control-plane-hitl/`](https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/foundry-control-plane-hitl/) neste repositório, e a implementação completa em produção pode ser auditada em [github.com/ReiJr/brasil-economia](https://github.com/ReiJr/brasil-economia).

---

## 2. Arquitetura: Separação Estrita de Data Plane Público vs. Control Plane Privado

O erro mais comum em plataformas com **Model Context Protocol (MCP)** é expor todas as ferramentas (leitura e escrita) no mesmo endpoint e na mesma identidade. Se um prompt injection ou um cliente externo alcançar esse servidor, o raio de explosão (*blast radius*) atinge toda a produção.

Na arquitetura em produção do MBC, aplicamos uma separação estrita em dois planos dentro da mesma fundação compartilhada de observabilidade e FinOps:

![Arquitetura em produção no Azure: Data Plane Público vs. Control Plane Multi-Agente Privado](https://raw.githubusercontent.com/ReiJr/blog-azure-nvidia-ia/main/posts/assets/04-foundry-control-plane-hitl/diagram-01-data-plane-vs-control-plane.png)
*Figura 1: Separação física e lógica de planos no resource group `rg-mbc-prod`. Apenas o Portal estático e o MCP read-only possuem exposição pública; toda a camada de agentes, MCP operacional e escrita de feature flags roda com ingress interno (`external: false`) e Entra ID RBAC.*

### O que roda em cada plano (verificado ao vivo via Azure CLI)

* **Data Plane Público (`100% Read-Only`):**

  + **Azure Static Web Apps (`mbcbr-prod-portal-swa`, Free Tier, `eastus2`):** serve o portal PWA, os artefatos estáticos `api/v1/*.json` e `llms.txt` com CDN global e HTTP 200 instantâneo.
  + **Azure Container Apps (`mbcbr-prod-mcp-api`, `brazilsouth`, `external: true`, `minReplicas: 0`, `maxReplicas: 5`):** expõe `POST /mcp` com **15 tools MCP cívicas determinísticas** (consulta de séries econômicas, emendas parlamentares, votações do Congresso e glossário) sem nenhum LLM no caminho crítico do cidadão. Sua Managed Identity possui apenas `AcrPull`, `Key Vault Secrets User` e `App Configuration Data Reader` (somente leitura).
* **Control Plane Multi-Agente Privado (`ingress.external: false`):**

  + **Microsoft Foundry (`mbcbr-prod-foundry-vmuiz`, `eastus2`) + Projeto Nativo (`mbcbr-prod-control-plane`):** hospeda os 6 agentes versionados com **model tiering FinOps**:
    - `gpt-4.1` (raciocínio): `mbc-commander:1` (Supervisor & Policy Router) e `editorial-director:1` (governança editorial e social).
    - `gpt-4.1-mini` (econômico): `obs-sentinel:1` (SRE/FinOps somente leitura), `release-captain:1` (CI/CD e revisões ACA), `topics-orchestrator:1` (pipelines de dados) e `feature-governor:1` (feature flags).
  + **Hosted Agent Runtime Privado (`mbcbr-prod-ctrl-agent`, `external: false`, `0 -> 2` réplicas):** aplica o enforcement de RBAC por especialista, a matriz de risco e o motor HITL antes de despachar qualquer chamada.
  + **MCP Toolboxes Privados (`mbcbr-prod-ctrl-mcp`, `external: false`, porta `8090`):** expõe **17 tools operacionais internas** via JSON-RPC 2.0 (consultas KQL no Log Analytics, listagem de revisões ACA, kill switch no Logic App, feature flags e disparo de pipelines).
  + **Azure App Configuration (`mbcbr-prod-appcfg-vmuiz`, SKU Free = US$ 0/mês, `disableLocalAuth: true`):** controla feature flags dinâmicas em runtime (`?beta=1` vs. `100%`).
  + **Trilha de Auditoria Privada (`control-plane-audit` no Blob Storage):** container privado (`publicAccess: None`) gravando eventos JSON append-only (`overwrite=False`) com hash SHA-256 do payload.

![Comparativo arquitetural e FinOps entre Data Plane Público e Control Plane Privado](https://raw.githubusercontent.com/ReiJr/blog-azure-nvidia-ia/main/posts/assets/04-foundry-control-plane-hitl/table-01-data-vs-control-plane-finops.png)
*Figura 2: Comparativo direto entre os dois planos em rede, autenticação, model tiering, escalabilidade e tradeoffs reais medidos em dezembro de 2026.*

---

## 3. Governança Determinística em Código: RBAC por Agente + Risk Matrix + HITL Durável

A regra de ouro que adotamos neste Control Plane é simples: **um agente jamais decide sozinho se pode executar uma ação mutável de produção**. Mesmo que o prompt do `mbc-commander` ou de um especialista sofra alucinação ou prompt injection, a execução passa por **três barreiras determinísticas em Python** antes de tocar qualquer recurso no Azure:

![Pipeline determinístico de governança: RBAC por agente, Risk Matrix Tier 0/1/2 e HITL Pause & Resume](https://raw.githubusercontent.com/ReiJr/blog-azure-nvidia-ia/main/posts/assets/04-foundry-control-plane-hitl/diagram-02-hitl-risk-matrix-flow.png)
*Figura 3: Fluxo completo de governança implementado em `policy/risk_matrix.py`, `policy/hitl_workflow.py` e `agents/commander.py`, validado com 12/12 testes unitários automatizados.*

### Barreira 1: RBAC estrito por especialista (`commander.py`)

Cada um dos 6 agentes possui uma tupla imutável `allowed_tools`. O `obs-sentinel` (SRE/Observability), por exemplo, tem permissão estritamente de leitura. Se ele tentar chamar `flags_set`, o runtime dispara `UnauthorizedToolError` e grava imediatamente um evento `status: "denied_rbac"` na trilha de auditoria.

### Barreira 2: Matriz de Risco Contextual e Fail-Closed (`risk_matrix.py`)

Classificar apenas pelo nome da ferramenta não basta: alterar uma feature flag de interface em modo preview (`?beta=1`, `rollout_pct=0`) tem risco completamente diferente de liberar uma flag de produção (`100%`) ou um namespace crítico (`pillar.*`, `ai.*`, `ops.editorial_auto_social`).

```
def classify_action(tool_name: str, payload: dict[str, Any] | None = None) -> RiskAssessment:
    args = payload or {}
    if tool_name in READ_ONLY_TOOLS:
        return RiskAssessment(RiskTier.TIER_0_READ_ONLY, False, "Leitura sem mutação.", "N/A")

    if tool_name == "flags_set":
        rollout_pct = int(args.get("rollout_pct", 100))
        flag_key = str(args.get("flag_key", ""))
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
            f"Alteração de '{flag_key}' com impacto em produção (rollout={rollout_pct}%).",
            f"Reverter '{flag_key}' no Azure App Configuration.",
        )

    # Fail-closed: qualquer tool desconhecida cai automaticamente em Tier 2 HITL!
    return RiskAssessment(
        RiskTier.TIER_2_PRODUCTION,
        True,
        f"Ferramenta '{tool_name}' não catalogada — política fail-closed exige HITL.",
        "Revisão manual do operador antes de executar.",
    )
```

### Barreira 3: Pausa Durável + Idempotência + Auditoria SHA-256 (`hitl_workflow.py`)

Quando uma chamada cai em **Tier 2**, o `HitlGate` **não executa a tool**:

1. Persiste a intenção com `action_id`, `impact_summary` exato (qual recurso, qual valor vai mudar), `rollback_plan` e uma `idempotency_key` única.
2. Retorna `status: "awaiting_approval"` ao operador.
3. Somente após aprovação explícita (`mbc-ops approvals approve <action_id>` ou `POST /approvals/resume` carregando o `X-MS-CLIENT-PRINCIPAL-ID` do Entra ID), a ação executa e registra `executed_after_hitl`.
4. Se alguém tentar reenviar a mesma aprovação duas vezes (*replay*), o gate responde `already_resolved` sem duplicar efeitos colaterais.

---

## 4. Infraestrutura como Código (Bicep) e Zero API Keys

Todo o Control Plane foi desenhado em `foundry_control_plane.bicep` como um deploy **100% incremental** sobre o resource group de produção já existente (`rg-mbc-prod`). Antes de aplicar, validamos com `az deployment group what-if`:

```
az deployment group what-if \
  --resource-group rg-mbc-prod \
  --template-file infra/azure/foundry_control_plane.bicep \
  --parameters @infra/azure/parameters.control_plane.example.json \
  operatorPrincipalId=<ENTRA_OBJECT_ID>
```

Resultado exato do pré-voo em produção:

* **`Create: 20`** (Foundry Account + Project + `gpt-4.1` + `gpt-4.1-mini` + App Configuration Free + 2 Container Apps privados + container `control-plane-audit` + 12 Role Assignments RBAC)
* **`Modify: 0` | `Delete: 0` | `Ignore: 13`** (zero impacto no portal público, no DNS ou no MCP de leitura)

Dois padrões de segurança do Bicep fazem toda diferença em produção:

1. **Ingress estritamente interno nos Container Apps do Control Plane:**

   ```
   configuration: {
     activeRevisionsMode: 'Multiple'
     ingress: {
       external: false
       targetPort: 8090
       transport: 'http'
       allowInsecure: false
     }
   }
   ```

   O FQDN gerado recebe automaticamente o domínio `.internal.*` dentro do ACA Environment (`mbcbr-prod-ctrl-mcp.internal.blueforest-...azurecontainerapps.io`), inacessível a partir da internet pública.
2. **RBAC com menor privilégio e escopo cirúrgico (zero segredos em variáveis de ambiente):**
   * `AcrPull` via `SystemAssigned` Managed Identity para puxar `mbc-ctrl-mcp:latest` e `mbc-ctrl-agent:latest` sem usuário/senha no ACR.
   * `App Configuration Data Owner` **apenas** para `mbcbr-prod-ctrl-mcp`, enquanto `mbcbr-prod-mcp-api` (público) recebe apenas `App Configuration Data Reader`.
   * `Storage Blob Data Contributor` escopado **exclusivamente** ao container `control-plane-audit` (e não à Storage Account inteira).
   * `Azure AI User` (`Foundry User`) atribuído à Managed Identity do `mbcbr-prod-ctrl-agent` e ao `operatorPrincipalId` do Entra ID.

---

## 5. Quatro lições reais que só aparecem quando você faz deploy de verdade

Artigos teóricos raramente mostram os atritos reais de produção. Durante o deploy ao vivo desse Control Plane na nossa assinatura Azure, encontramos e resolvemos **4 comportamentos reais** que economizam horas de depuração para qualquer equipe de plataforma:

### Lição 1: `RequestConflict` ao criar Projeto Foundry e Deployments de Modelo em paralelo no Bicep

Ao aplicar o Bicep pela primeira vez, `foundryProject` (`Microsoft.CognitiveServices/accounts/projects`) e `miniDeployment` (`Microsoft.CognitiveServices/accounts/deployments`) foram disparados simultaneamente pelo ARM sobre o mesmo recurso pai (`mbcbr-prod-foundry-vmuiz`). O resultado foi o clássico erro:

```
RequestConflict: Another operation is in progress on the resource
'.../Microsoft.CognitiveServices/accounts/mbcbr-prod-foundry-vmuiz'.
```

**Correção definitiva no Bicep:** encadear explicitamente a dependência dos filhos do recurso `AIServices`:

```
resource miniDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-04-01-preview' = if (deployDefaultModels) {
  parent: foundryAccount
  name: miniModelName
  dependsOn: [
    foundryProject
  ]
  ...
}
```

Com `foundryProject -> miniDeployment -> reasoningDeployment` serializados, o deploy roda limpo do início ao fim.

### Lição 2: Migração do SDK `azure-ai-projects` 1.x para 2.x (`2.12.1`)

Ao rodar `mbc-ops foundry-sync --apply` usando o SDK mais recente (`azure-ai-projects==2.12.1`), o método antigo das versões beta 1.x (`client.agents.create_agent(...)`) não existe mais e lança `AttributeError: 'AgentsOperations' object has no attribute 'create_agent'`.

Na API v2 do Microsoft Foundry, agentes são **versionados nativamente** via `create_version` + `PromptAgentDefinition`:

```
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential

client = AIProjectClient(
    endpoint=settings.foundry_project_endpoint,
    credential=DefaultAzureCredential(),
)

created = client.agents.create_version(
    agent_name=spec.name,
    definition=PromptAgentDefinition(
        model=spec.model_deployment,
        instructions=spec.instructions,
    ),
    description=spec.role,
    metadata={"project": "movimento-brasil-conhece"},
)
```

Após atualizar `specs.py`, todos os **6 agentes** foram registrados ao vivo com **HTTP 200** via token Entra ID (`DefaultAzureCredential -> AzureCliCredential`), sem nenhuma API key:

* `mbc-commander:1` (`gpt-4.1`)
* `obs-sentinel:1` (`gpt-4.1-mini`)
* `editorial-director:1` (`gpt-4.1`)
* `release-captain:1` (`gpt-4.1-mini`)
* `topics-orchestrator:1` (`gpt-4.1-mini`)
* `feature-governor:1` (`gpt-4.1-mini`)

### Lição 3: O `HTTP 403` no Azure App Configuration que provou que o Zero-Trust funcionou

Ao testar o briefing operacional localmente com a própria conta humana (*Owner* da assinatura Azure), a chamada `GET https://mbcbr-prod-appcfg-vmuiz.azconfig.io/kv` retornou **HTTP 403**.

Isso não foi um bug, mas sim a confirmação prática de que `disableLocalAuth: true` está protegendo o Data Plane: no Azure, ser *Owner* no plano de controle (ARM) **não** concede leitura de chaves no plano de dados do App Configuration. Apenas a Managed Identity do `mbcbr-prod-ctrl-mcp` (`App Configuration Data Owner`) e a do `mbcbr-prod-mcp-api` (`Data Reader`) têm acesso em runtime.

### Lição 4: O tradeoff real do Scale-to-Zero (`minReplicas: 0`) em probes sintéticos

Com `minReplicas: 0` nos Container Apps, Log Analytics limitado a `0.5 GB/dia`, Static Web Apps Free e App Configuration Free, o gasto real medido no `mbcbr-prod-monthly-budget` ficou em **R$ 8,16** (cerca de US$ 1,40).

O preço dessa economia apareceu no primeiro `mbc-ops status --probe-remote`: enquanto o Static Web App respondeu `HTTP 200` instantaneamente, o probe curto contra `mbcbr-prod-mcp-api/health` sofreu timeout no primeiro hit porque o container estava dormindo em `0` réplicas e precisou de ~6 a 10 segundos para acordar. Em arquiteturas FinOps com scale-to-zero, **probes de observabilidade precisam ter timeout consciente de cold start (15s+) ou retry com backoff**, evitando falsos alertas de indisponibilidade.

---

## 6. Demo ao vivo e laboratório reproduzível

Abaixo está o fluxo completo consolidando os outputs reais capturados no terminal (`what-if`, provisionamento dos 6 agentes no Foundry v2, bloqueio RBAC do `obs-sentinel` e aprovação HITL Tier 2):

![Demo animada do Control Plane no Microsoft Foundry: what-if, sync dos 6 agentes, bloqueio RBAC e aprovação HITL](https://raw.githubusercontent.com/ReiJr/blog-azure-nvidia-ia/main/posts/assets/04-foundry-control-plane-hitl/demo-04-foundry-sync-hitl.gif)
*Figura 4: Sequência real de validação do Control Plane em `rg-mbc-prod` — do `what-if` aditivo ao registro dos 6 agentes no Foundry v2 e enforcement determinístico de RBAC e HITL.*

### Como testar agora na sua máquina (sem custo e sem credenciais Azure)

No repositório da série, deixei o recorte limpo e executável em [`examples/foundry-control-plane-hitl/`](https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/foundry-control-plane-hitl/):

```
git clone https://github.com/ReiJr/blog-azure-nvidia-ia.git
cd blog-azure-nvidia-ia
python examples/foundry-control-plane-hitl/risk_matrix_hitl_demo.py
```

O script executa os 3 cenários essenciais em menos de 1 segundo:

1. Tentativa de mutação pelo agente read-only (`obs-sentinel -> flags_set`) bloqueada com `denied_rbac`.
2. Feature flag em modo preview (`beta_only=True, rollout_pct=0`) liberada como `tier_1_reversible`.
3. Feature flag em `100%` pausada em `awaiting_approval` (Tier 2 HITL), aprovada com `idempotency_key` e protegida contra replay (`already_resolved`).

E se você quiser auditar a arquitetura completa em produção (incluindo os dois Biceps, Dockerfiles, 12 testes unitários, MCP Server público e os estudos macroeconômicos rodados em GPU NVIDIA L4), o repositório está 100% aberto em [github.com/ReiJr/brasil-economia](https://github.com/ReiJr/brasil-economia).

---

## 7. Conclusão e conversa com a comunidade

Levar agentes de IA para produção no Azure não exige começar com clusters gigantes nem abrir mão de segurança ou FinOps. Separar **Data Plane público (read-only)** de **Control Plane privado (ingress interno)**, aplicar **RBAC + Risk Matrix + HITL em código determinístico** e usar **Entra ID sem API keys** já entrega uma base sólida de engenharia de plataforma por uma fração mínima de custo.

Na **Edição #05**, vamos avançar para o próximo degrau de isolamento: **Microsoft Foundry Hosted Agents em Azure Container Apps vs. BYO-AKS com Agent Sandbox (Kata VM isolation)** — comparando na prática quando o modelo serverless/ACA que vimos hoje é suficiente e em quais cenários de rede privada, egress estrito ou workloads especializados vale assumir o custo operacional de um cluster AKS dedicado.

**Quero ouvir a experiência de vocês nos comentários:**

1. Nos projetos com agentes que vocês estão construindo hoje, a trava de **HITL** está no código determinístico (fora do LLM) ou ainda depende de instruções no prompt?
2. Como vocês estão lidando com o tradeoff entre **scale-to-zero (FinOps)** e **cold start** em endpoints MCP / APIs de agentes?
3. Algum outro cenário de **Microsoft Foundry + RBAC / Bicep** que vocês gostariam de ver testado ao vivo nas próximas edições?

---

## 8. Fontes e Referências Oficiais

* **Microsoft Learn — Microsoft Foundry Agent Service Overview:** <https://learn.microsoft.com/en-us/azure/foundry/agents/overview>
* **Microsoft Learn — Azure AI Foundry Agents Documentation:** <https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview>
* **Microsoft Learn — Role-Based Access Control (RBAC) for Azure AI Foundry:** <https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/rbac-azure-ai-foundry>
* **Microsoft Learn — Azure Container Apps Ingress Overview (External vs. Internal):** <https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview>
* **Microsoft Learn — Azure App Configuration Overview:** <https://learn.microsoft.com/en-us/azure/azure-app-configuration/overview>
* **Microsoft Learn — Azure Built-in Roles (RBAC):** <https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles>
* **Microsoft Learn — Enable Azure Monitor OpenTelemetry for Python:** <https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable>
* **Model Context Protocol (MCP) — Official Specification:** <https://modelcontextprotocol.io/specification/2025-03-26>
* **Repositório Aberto em Produção (Portal MBC + Control Plane):** <https://github.com/ReiJr/brasil-economia>
* **Portal Movimento Brasil Conhece (Produção):** <https://brasilconhece.com.br/>
