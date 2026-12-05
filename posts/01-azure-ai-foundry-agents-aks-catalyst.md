---
title: "Microsoft Foundry na prática: da plataforma aos Hosted Agents (Serverless vs. AKS) e o potencial do Azure Catalyst"
subtitle: "Um guia de arquitetura sobre Microsoft Foundry, Foundry Agent Service, execução em AKS próprio e a modernização agêntica de legados apresentada no Ignite 2026."
slug: "microsoft-foundry-na-pratica-agents-aks-azure-catalyst"
tags: ["Azure", "AzureAIFoundry", "AI", "Kubernetes", "DevOps"]
---

![Capa da Edição #01 — Microsoft Foundry, Agents, AKS e Azure Catalyst](./assets/01-azure-ai-foundry/cover-01-azure-ai-foundry-agents-catalyst.jpg)
*Capa — Edição #01 (Trilha Microsoft Azure AI): da plataforma Microsoft Foundry aos Hosted Agents em AKS e modernização agêntica com Azure Catalyst.*

# Microsoft Foundry na prática: da plataforma aos Hosted Agents (Serverless vs. AKS) e o potencial do Azure Catalyst

Na nossa edição de estreia (*"Hello, World!"*), combinamos que esta série alternaria entre conteúdos integrando Azure + NVIDIA e mergulhos dedicados a apenas um dos dois ecossistemas. Hoje inauguramos oficialmente a **Trilha Microsoft Azure AI**, olhando de ponta a ponta para o **Microsoft Foundry** (a evolução unificada do *Azure AI Foundry*).

O objetivo aqui não é repetir marketing de portal, mas entender **como a plataforma se organiza para produção**, como o **Foundry Agent Service** muda o jogo na construção de agentes corporativos, **quando hospedar seus agentes no modo Serverless vs. no seu próprio AKS** e por que o anúncio do **Azure Catalyst no Microsoft Ignite 2026** (evolução agêntica do antigo *Azure Migrate*) tem um potencial gigantesco para o legado das grandes empresas.

---

## 1. Microsoft Foundry por dentro: muito além de um catálogo de modelos

Um erro comum é enxergar o **Microsoft Foundry** apenas como "um lugar para chamar modelos GPT ou Llama". Na prática, a Microsoft consolidou nele cinco camadas complementares desenhadas para times de **AI Platform, Engenharia e SRE/DevOps**:

![Microsoft Foundry — Visão Integrada da Plataforma](./assets/01-azure-ai-foundry/diagram-01-foundry-platform-pillars.png)
*Figura 1 — Visão integrada do Microsoft Foundry: experiência de desenvolvimento, os 4 pilares de runtime (Models, Agent Service, IQ e Tools) e o Foundry Control Plane.*

1. **Foundry Models:** catálogo curado com modelos proprietários, *open-weights* e parceiros (GPT, modelos de raciocínio, Phi, Llama, DeepSeek e NIMs) acessíveis por uma experiência unificada de SDK (`azure-ai-projects`) e endpoints padronizados (`/openai/v1/`). Isso permite trocar o modelo subjacente sem reescrever sua aplicação.
2. **Foundry Agent Service:** runtime gerenciado para construir, versionar, governar e escalar agentes de IA — indo de agentes declarativos até containers customizados.
3. **Foundry IQ:** a evolução do *Azure AI Search* voltada para **grounding corporativo**. Conecta agentes diretamente a fontes estruturadas e não estruturadas como **Microsoft Fabric (OneLake)**, **SharePoint**, **Azure Cosmos DB** e **Azure SQL**, devolvendo respostas fundamentadas com citações verificáveis.
4. **Foundry Tools:** APIs e capacidades prontas (antigos *Azure AI Services*), incluindo **Azure AI Content Safety** (guardrails e *prompt shields* em tempo real), Vision, Speech e Document Intelligence.
5. **Foundry Control Plane & Governança:** é onde a visão corporativa fecha a conta — integra **Microsoft Entra Agent ID** (identidade explícita e dedicada por agente + *Entra Agent Registry*), **Microsoft Purview** (governança de dados), **Microsoft Defender for Cloud**, isolamento em **VNet / Private Link**, além de **Observabilidade e Evaluations** unificados com **Application Insights** e integração nativa com **VS Code** e `azd` em pipelines CI/CD.

---

## 2. Foundry Agent Service: projetando aplicações agênticas de verdade

Quando falamos de agentes em produção, o desafio raramente é "fazer o LLM chamar uma função em um script local". O desafio real é manter **estado de conversa**, **memória persistente**, **autenticação segura em ferramentas corporativas**, **rastreabilidade de cada decisão** e **controle de qualidade contínuo**.

O **Foundry Agent Service** ataca exatamente esse espectro, oferecendo três caminhos conforme o nível de controle que a sua equipe precisa:

- **Prompt Agents (e Voice-enabled Prompt Agents):** agentes declarativos configurados via portal ou código, com suporte nativo inclusive a interações de voz em tempo real (*Voice Live*).
- **Hosted Agents:** você empacota seu próprio código e framework — como **Microsoft Agent Framework**, **LangGraph**, **Semantic Kernel** ou Python/C# customizado — dentro de um **container** e deixa o Foundry orquestrar invocação, identidade, versionamento e escala.
- **Foundry Toolboxes, MCP e Agent Skills:**
  - Com **Foundry Toolboxes**, você cura um conjunto de ferramentas uma única vez (*Web Search*, *File Search*, *Code Interpreter*, funções customizadas, especificações OpenAPI e **servidores MCP**) e compartilha tudo com múltiplos agentes por meio de um **endpoint MCP gerenciado**, com autenticação e governança centralizadas.
  - Com **Agent Skills (Preview)**, regras procedurais e políticas de comportamento são separadas do código em pastas versionadas (`SKILL.md` + referências).
  - Com o **Agent Optimizer (Preview)**, a plataforma analisa o comportamento real do agente em execução e sugere melhorias automáticas em instruções, descrições de ferramentas e escolha de modelos.

Além disso, na hora de ir para produção, você promove o agente de um projeto de desenvolvimento para uma **Agent Application** — com endpoint estável, identidade própria no Entra ID e publicação em canais como **Microsoft Teams** e **Microsoft Copilot**.

---

## 3. Hosted Agents: Serverless na plataforma vs. no seu próprio AKS (BYO-AKS)

Uma das decisões arquiteturais mais importantes para quem atua como **SRE / Platform Engineer** no ecossistema Microsoft é escolher **onde o workload do seu Hosted Agent vai rodar**: na infraestrutura **Serverless gerenciada pelo Foundry** ou no **seu próprio cluster Azure Kubernetes Service (BYO-AKS — em Preview)**.

![Foundry Hosted Agents: Serverless Gerenciado vs. Seu Próprio AKS](./assets/01-azure-ai-foundry/diagram-02-hosted-serverless-vs-own-aks.png)
*Figura 2 — Separação entre Service Plane (Microsoft Foundry) e Workload Plane nos modelos Hosted Serverless e Customer-Managed AKS (Preview).*

O ponto mais elegante dessa arquitetura é que, **mesmo rodando no seu AKS**, o **Foundry Agent Service continua sendo o Service Plane único** (ponto de entrada para deploy, versionamento, autenticação, SDK/API e governança). O que muda é o **Workload Plane**: componentes gerenciados pelo Foundry traduzem o deploy do agente em recursos nativos do Kubernetes e roteiam as invocações diretamente para os pods dentro do seu cluster!

### O que você precisa provisionar no modo Own AKS (BYO-AKS)

Para operar **Hosted Agents no seu próprio AKS**, a arquitetura se divide em três domínios (Foundry Service Plane, AKS Control Plane operado pelo Azure e o seu Workload Plane) e exige recursos de suporte bem definidos no seu tenant:

1. **Cluster AKS elegível** onde os nós e pods de sandbox dos agentes são executados.
2. **Azure Container Registry (ACR)** para armazenar e distribuir as imagens dos seus agentes com controle de acesso privado.
3. **Duas Managed Identities dedicadas (princípio do menor privilégio):**
   - *Hosting User-Assigned Managed Identity* (com `Reader`, `Kubernetes Extension Contributor` no AKS e `Managed Identity Federated Identity Credential Contributor`).
   - *Workload User-Assigned Managed Identity* (usada pelos pods dos agentes, com `Storage Blob Data Contributor` na conta de armazenamento).
4. **Storage Account `StorageV2` dedicado** (Hot tier, apenas HTTPS com TLS 1.2+, *shared-key* e acesso anônimo desabilitados, *hierarchical namespace* desabilitado) utilizado pela integração para recursos como **session snapshots**.

### Novidades de infraestrutura para agentes no AKS (Ignite 2026)

No **Ignite 2026**, a Microsoft reforçou justamente a ponte entre **Microsoft Foundry e AKS** com três avanços diretos para produção:
- **Agent Sandbox extension for AKS:** executa código gerado por agentes em sandboxes gerenciados com **isolamento em nível de VM por sessão** e *pre-warmed pools* para reduzir *cold start* (além de integração com *Azure Confidential Computing*).
- **Agent Grid:** camada de rede e segurança para agentes se comunicarem com outros agentes, modelos, ferramentas e serviços Azure via conexões autenticadas e criptografadas, com políticas por identidade e **isolamento *default-deny***.
- **Context & State Caching:** reutilização de contexto processado em agentes de longa duração sem recomputar tudo na GPU a cada turno — mantendo o cache durável dentro do seu tenant Azure, reduzindo latência e custo.

### Comparativo prático: Hosted Serverless vs. Hosted no Próprio AKS

| Dimensão | Hosted Agent (Serverless Gerenciado) | Hosted Agent no Próprio AKS (BYO-AKS — Preview) |
| :--- | :--- | :--- |
| **Gestão de Infraestrutura** | Zero gestão de nós ou clusters; a Microsoft gerencia runtime, scaling e patching. | Controle total do time de plataforma sobre node pools, capacidade, upgrades e políticas. |
| **Fronteira de Operação** | Service Plane e Workload Plane 100% gerenciados pela Microsoft. | Service Plane no Foundry + Workload Plane rodando no seu cluster AKS. |
| **Rede & Compliance** | Isolamento multi-tenant gerenciado e endpoints padrão da plataforma. | Zero-Trust corporativo: VNet própria, firewalls internos, Private Link e Agent Grid (*default-deny*). |
| **Hardware & Customização** | Tiers serverless padronizados pela plataforma. | Node pools dedicados (incluindo GPUs), *Agent Sandbox* com isolamento VM e tuning fino. |
| **Latência & Cold Start** | Pode apresentar *cold start* em containers ociosos ao escalar do zero. | *Pre-warmed pools* e pods aquecidos reduzem latência em fluxos interativos críticos. |
| **Perfil Ideal** | Times focados em velocidade máxima (*time-to-market*) sem equipe dedicada de K8s. | Empresas reguladas ou plataformas já maduras em AKS/GitOps com requisitos rígidos de rede e soberania. |

---

## 4. Mão na Massa: invocando um Agente SRE no Microsoft Foundry

Veja abaixo o fluxo prático de um agente SRE conectado ao **Microsoft Foundry** usando autenticação corporativa via **Microsoft Entra ID** (`DefaultAzureCredential` — sem chaves estáticas no código!), consultando ferramentas gerenciadas e exportando traces para o Application Insights:

![Demo prática: Microsoft Foundry Agent Service em execução](./assets/01-azure-ai-foundry/demo-01-foundry-agent-terminal.gif)
*Figura 3 — Demonstração prática em terminal: agente SRE no Microsoft Foundry autenticando via Microsoft Entra ID, invocando Foundry Toolbox (MCP) + Foundry IQ e devolvendo recomendações de FinOps.*

### Código Python (`examples/foundry_sre_agent.py`)

Instale as bibliotecas oficiais do cliente de projeto e autenticação Azure:

```bash
pip install azure-ai-projects azure-identity openai
```

Configure o endpoint do seu projeto no Microsoft Foundry (usando sua sessão `az login` ou Managed Identity em produção):

```bash
export AZURE_FOUNDRY_PROJECT_ENDPOINT="https://<seu-recurso>.services.ai.azure.com/api/projects/<seu-projeto>"
export FOUNDRY_MODEL_DEPLOYMENT="gpt-4o"
```

```python
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project_client = AIProjectClient(
    endpoint=os.environ["AZURE_FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

openai_client = project_client.get_openai_client()

response = openai_client.responses.create(
    model=os.environ.get("FOUNDRY_MODEL_DEPLOYMENT", "gpt-4o"),
    instructions=(
        "Você é um arquiteto especialista em Microsoft Foundry, AKS, "
        "FinOps e SRE. Responda de forma objetiva e acionável."
    ),
    input=(
        "Avalie um cluster AKS com node pool NC-series rodando a 24% de uso "
        "fora do horário comercial e sugira 3 ações práticas de FinOps."
    ),
)

print(response.output_text)
```

> **Dica de arquitetura:** o mesmo padrão de SDK (`AIProjectClient` + `DefaultAzureCredential`) funciona tanto no seu ambiente local quanto dentro de um **Hosted Agent** rodando em Serverless ou no seu **próprio AKS** com *Workload Identity* — zero segredos *hardcoded* em repositórios.

---

## 5. Destaque do Ignite 2026: Azure Catalyst e a modernização agêntica do legado

Se existe uma dor que trava quase toda grande empresa na hora de adotar IA em escala, essa dor tem nome: **sistemas legados e décadas de dívida técnica**.

Não adianta construir agentes sofisticados no Microsoft Foundry se os dados e as regras de negócio centrais continuam presos em monólitos antigos, sem documentação atualizada e com dependências obscuras entre aplicações e bancos de dados.

Foi exatamente nesse ponto que a Microsoft apresentou no **Ignite 2026** o **Azure Catalyst** — a evolução (e rebranding estratégico) do antigo **Azure Migrate** para uma plataforma completa de **modernização agêntica (*agentic modernization*)**.

![Ignite 2026: Azure Catalyst — Modernização Agêntica de Sistemas Legados](./assets/01-azure-ai-foundry/diagram-03-azure-catalyst-modernization.png)
*Figura 4 — Fluxo de modernização agêntica do Azure Catalyst (Ignite 2026): da descoberta automatizada até o código-fonte, planejamento de ondas (CAF/WAF) e execução integrada com GitHub Copilot.*

### Por que o Azure Catalyst tem um potencial enorme para grandes empresas?

1. **Vai muito além do *lift-and-shift*:** o antigo Azure Migrate era excelente para levantar inventário de VMs e migrar infraestrutura. O **Azure Catalyst** une **Azure Migrate + GitHub Copilot modernization** em um único fluxo contínuo cobrindo **aplicações, dados e infraestrutura**.
2. **Agentes que mapeiam da infra até o código-fonte:** agentes de IA analisam automaticamente dependências profundas do ambiente inteiro e cruzam esse grafo diretamente com o **código-fonte**. Times de infraestrutura e desenvolvimento passam a trabalhar sobre o mesmo mapa real do sistema — eliminando meses de arqueologia manual.
3. **Planejamento orientado a *Value Uplift*:** a plataforma compara opções de modernização pesando **custo vs. ganhos de resiliência, agilidade e produtividade**, gerando ondas priorizadas de migração já alinhadas ao **Cloud Adoption Framework (CAF)** e ao **Well-Architected Framework (WAF)**.
4. **Do plano direto para o código (*Plan to Code*):** assim que as diretrizes e ondas são definidas, os times de engenharia assumem a execução com o **GitHub Copilot** para refatorar e modernizar aplicações e bancos legados — transformando sistemas críticos antigos em plataformas *cloud-native* prontas para se conectar ao **Microsoft Foundry**, **Foundry IQ** e **Agents**.

Na visão de quem já participou de projetos reais de migração corporativa, o maior ganho do Azure Catalyst não é "substituir arquitetos", mas **comprimir drasticamente a fase mais cara e arriscada** — descoberta de dependências ocultas e tradução do plano de arquitetura para código refatorado.

---

## Próximos passos da série

Todo o código e os diagramas desta edição estão abertos no repositório:
- **GitHub:** https://github.com/ReiJr/blog-azure-nvidia-ia
- **Blog Hashnode:** https://azure-nvidia-ai.hashnode.dev/

Na próxima edição, voltamos para a interseção **Azure + NVIDIA** colocando a mão na massa em **AKS + NVIDIA GPU Operator** (provisionamento de GPUs no Kubernetes, particionamento com MIG e observabilidade com DCGM Exporter).

---

## Vamos conversar?

Quero ouvir a experiência real de quem está desenhando ou operando essas arquiteturas hoje:

1. **No seu ambiente atual, para rodar agentes em produção você iria de Hosted Serverless no Foundry ou direto para o seu próprio AKS (BYO-AKS)?** O que pesa mais na sua empresa: velocidade de entrega ou controle rígido de rede/compliance?
2. **Você já usa MCP / Toolboxes ou ainda integra ferramentas diretamente no código dos agentes?**
3. **Olhando para o legado da sua empresa, onde você vê o maior potencial do Azure Catalyst:** descoberta de dependências, modernização de bancos de dados ou refatoração de monólitos .NET/Java?

Deixe sua opinião ou dúvida nos comentários — ela ajuda a direcionar as próximas edições da série!

---

## Fontes e Referências Oficiais

- **Microsoft Azure — Microsoft Foundry (Página Oficial do Produto):** [https://azure.microsoft.com/en-us/products/ai-foundry/](https://azure.microsoft.com/en-us/products/ai-foundry/)
- **Microsoft Learn — What is Microsoft Foundry Agent Service? (Overview):** [https://learn.microsoft.com/en-us/azure/foundry/agents/overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- **Microsoft Learn — Hosted Agent on Your Own AKS: Architecture and Resources (Preview):** [https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- **Microsoft Azure Blog (Ignite 2026) — Introducing Azure Catalyst Agentic Modernization and New AI Infrastructure Innovations:** [https://azure.microsoft.com/en-us/blog/introducing-azure-catalyst-agentic-modernization-and-new-ai-infrastructure-innovations/](https://azure.microsoft.com/en-us/blog/introducing-azure-catalyst-agentic-modernization-and-new-ai-infrastructure-innovations/)
- **Repositório da Série (código, diagramas e templates):** [https://github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia)
