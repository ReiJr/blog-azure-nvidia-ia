---
title: "NVIDIA OpenShell e Nemotron no Microsoft Foundry: segurança Zero-Trust para agentes autônomos em produção"
subtitle: "Como o runtime open-source NVIDIA OpenShell (CNCF), o OpenShell-Research, o monitor em silício NVIDIA Sentry e os modelos Nemotron no Azure elevam a barra de segurança para agentes."
slug: "nvidia-openshell-nemotron-microsoft-foundry-seguranca-agentes"
tags: ["NVIDIA", "Azure", "AI", "Security", "Kubernetes"]
---

![Capa da Edição #02 — NVIDIA OpenShell, Sentry e Nemotron no Microsoft Foundry](./assets/02-nvidia-openshell-nemotron/cover-02-nvidia-openshell-nemotron-foundry.jpg)
*Capa — Edição #02 (Trilha Integrada NVIDIA + Azure): confinamento Zero-Trust de agentes com NVIDIA OpenShell conectado a modelos NVIDIA Nemotron no Microsoft Foundry.*

# NVIDIA OpenShell e Nemotron no Microsoft Foundry: segurança Zero-Trust para agentes autônomos em produção

Na edição passada, uma das conversas mais ricas nos comentários girou em torno de uma pergunta inevitável para qualquer time de **AI Platform, SecOps e SRE**: *como isolar agentes autônomos de verdade quando eles começam a escrever código, abrir PRs, rodar testes e chamar APIs corporativas?*

Enquanto agentes eram apenas chatbots respondendo texto, colocar um bom *system prompt* e um filtro de conteúdo parecia suficiente. Mas, no momento em que o agente ganha terminal, acesso a arquivos, pacotes e credenciais, **confiar apenas na camada de prompt quebra**. Um único *prompt injection* escondido em uma issue, log ou página web pode induzir o modelo a tentar exfiltrar segredos ou chamar endpoints não autorizados.

É exatamente esse problema que uma das novidades mais quentes do ecossistema NVIDIA ataca de frente: o **NVIDIA OpenShell** — agora projeto *Sandbox* na **CNCF** (`ai-openshell/openshell`, já ultrapassando 22 mil estrelas no GitHub, sob licença Apache 2.0) — acompanhado do repositório aberto **NVIDIA/OpenShell-Research**, da arquitetura em silício **NVIDIA Sentry** e da família de modelos abertos **NVIDIA Nemotron** rodando via **Microsoft Foundry**.

---

## 1. O que é o NVIDIA OpenShell (e por que ele muda o paradigma)?

A tese central do **OpenShell** é simples e brutalmente pragmática: **a segurança do agente não pode depender do próprio agente se comportar bem**. O controle precisa estar **fora do processo do agente**, aplicado no ambiente de execução e no kernel.

O OpenShell funciona como um **runtime seguro e privado para frotas de agentes autônomos** com dois pilares complementares:

1. **Enforce em nível de kernel (*Zero-Trust por padrão*):** cada agente roda em um sandbox isolado. Controles de kernel restringem quais arquivos podem ser lidos/escritos e quais *syscalls* podem ser executadas, enquanto toda conexão de saída passa por uma política **default-deny** antes de deixar o sandbox.
2. **Isolamento real de credenciais:** o agente **nunca vê tokens ou chaves reais** dentro do container. O **OpenShell Gateway** injeta credenciais apenas nas requisições HTTP destinadas a hosts explicitamente aprovados na política de egress. Mesmo se o agente for manipulado por *prompt injection*, não há segredo para ler nem rota de rede para exfiltrar.
3. **Verificação formal de políticas (`Policy Prover`):** antes de uma mudança de política ser aprovada, o OpenShell aplica **verificação formal** para detectar acessos perigosos que a alteração liberaria (como enviar credenciais para um novo host ou liberar um método de API sensível), pausando a mudança para revisão humana.

Um detalhe excelente para times de engenharia: o OpenShell é **agnóstico a modelo e a framework**. Ele protege agentes construídos com **Codex**, **OpenCode**, **Claude Code**, **GitHub Copilot CLI**, **LangGraph**, **NeMo** ou qualquer *harness* customizado.

---

## 2. OpenShell no Kubernetes (padrão GLAMR) e o papel do `OpenShell-Research`

Para quem opera **Kubernetes** (como **AKS** no Azure), o padrão arquitetural demonstrado pela NVIDIA (**GLAMR + OpenShell**) mostra como levar esse isolamento para escala corporativa de forma limpa e declarativa:

![NVIDIA OpenShell no Kubernetes — Execução Zero-Trust para Agentes Autônomos](./assets/02-nvidia-openshell-nemotron/diagram-01-openshell-k8s-architecture.png)
*Figura 1 — Padrão Kubernetes (GLAMR + OpenShell): separação entre UX Agent de escopo restrito, execução confinada em OpenShell Sandbox via Sandbox CRD, logs segregados e egress default-deny com allowlist estrita.*

Repare em quatro decisões de arquitetura que qualquer SRE/DevOps reconhece como boas práticas sólidas:

- **Separação de privilégios entre agentes:** o **UX Agent** (conectado a Slack, GitHub, GitLab ou Linear) é rápido e tem pouquíssimas ferramentas — ele nunca toca código nem segredos. O trabalho pesado é delegado ao **Execution Worker**, que dispara sandboxes efêmeros via **OpenShell Gateway**.
- **Operação nativa de Kubernetes:** o Gateway traduz solicitações em um **`Sandbox CRD`**, e o **Controller** gerencia os pods (suportando workloads de **CPU e GPU**) com políticas de egress `default-deny` permitindo apenas destinos aprovados: **GitHub/GitLab**, **Inference Hub (Model APIs)**, **Serviços Internos** e **Package Registries**.
- **Auditoria em duas camadas:** **Agent Logs** (prompts, ferramentas e raciocínio) separados de **Sandbox Logs** (acessos a arquivos, *syscalls* e tentativas de rede bloqueadas).

### O que está acontecendo no `NVIDIA/OpenShell-Research`?

O repositório [NVIDIA/OpenShell-Research](https://github.com/NVIDIA/OpenShell-Research) funciona como o **diário aberto de pesquisa e engenharia** construído sobre o runtime do OpenShell (organizado em `research/`, `tools/` e `use-case-examples/`). Entre as frentes mais interessantes exploradas ali estão:
- **Métodos formais e *Policy Proving*:** provar matematicamente o impacto de mudanças de permissão e políticas temporais em agentes de longa duração.
- **Linguagens de política decidíveis (como Cedar):** para comparar e auditar políticas de acesso sem ambiguidade.
- **Simulações adversariais:** testar cenários reais de ataque — por exemplo, se um agente comprometido consegue convencer um agente revisor a autoaprovar permissões indevidas.

---

## 3. Olhando para o futuro próximo: OpenShell + NVIDIA Sentry (Defesa em Silício)

Além da fronteira de software no kernel, a arquitetura de referência da **NVIDIA Open Agent Safety Platform** combina o **OpenShell** com o **NVIDIA Sentry** — um monitor contínuo **out-of-band rodando diretamente em silício** nas DPUs **NVIDIA BlueField-4** (via **NVIDIA DOCA**) junto à infraestrutura **NVIDIA Vera**:

![Arquitetura de Referência: NVIDIA OpenShell + NVIDIA Sentry](./assets/02-nvidia-openshell-nemotron/diagram-02-openshell-sentry-defense-in-depth.png)
*Figura 2 — Defesa em profundidade da NVIDIA Open Agent Safety Platform: fronteira de runtime (OpenShell) combinada ao monitor out-of-band em hardware (NVIDIA Sentry em BlueField-4 DPU) com contenção em milissegundos.*

Por que o **Sentry** chama tanta atenção em ambientes altamente regulados? Porque ele opera **fisicamente fora do sistema operacional do host** onde o agente roda: inspeciona telemetria confiável (*Prompts, Tools, Data, Models e Policies*) sem roubar compute da aplicação e consegue colocar um agente anômalo em **quarentena em milissegundos** diretamente no hardware.

---

## 4. NVIDIA Nemotron + Microsoft Foundry: onde os dois ecossistemas se encontram na prática

Agora vem a ponte prática que une a novidade da NVIDIA diretamente à sua stack **Microsoft Azure**: **como usar a família NVIDIA Nemotron dentro do Microsoft Foundry junto com o OpenShell?**

A família **NVIDIA Nemotron** evoluiu para modelos *open-weights* de raciocínio e agentes baseados em **arquiteturas híbridas (Mamba-2 + Attention + Mixture-of-Experts / MoE)**, com suporte a **rastreamento de raciocínio configurável** (você pode ligar o *reasoning* para tarefas complexas e desligar para respostas de baixa latência), **Multi-Token Prediction (MTP)** e quantização otimizada (como **NVFP4**).

Dentro do **Microsoft Foundry (Azure AI Foundry)**, modelos Nemotron ficam disponíveis no **Model Catalog** empacotados como microserviços **NVIDIA NIM** prontos para rodar sobre GPUs Azure com governança de VNet, Private Link e Entra ID.

### Qual modelo Nemotron escolher no Microsoft Foundry?

| Modelo / NIM Nemotron | Arquitetura & Diferencial | Caso de Uso Prático com Agentes | Como conectar no Microsoft Foundry + OpenShell |
| :--- | :--- | :--- | :--- |
| **Nemotron-3 Ultra / Super** | Híbrido Mamba-2 + MoE de alta capacidade, *reasoning* configurável e forte em *tool-calling* e código. | Agentes de engenharia, refatoração de código, análise SRE multi-etapas e orquestração complexa. | Deploy via Foundry Model Catalog (NIM) atuando como o **Inference Hub** aprovado no egress do OpenShell. |
| **Nemotron-3 Nano** | Modelo compacto de altíssima eficiência e custo mínimo (com opção de raciocínio ligado/desligado). | **UX / Triage Agent** (como no padrão GLAMR), roteamento rápido, sub-agentes especializados e edge. | Ideal para a camada rápida de triagem antes de acionar um sandbox pesado ou modelo maior. |
| **NVIDIA Nemotron Parse NIM** | VLM especializado em leitura de documentos, extração de tabelas, layouts e *bounding boxes*. | Ingestão de PDFs técnicos, contratos e manuais complexos para alimentar **Foundry IQ** / RAG. | Roda como serviço de ingestão corporativa dentro da VNet Azure antes da indexação no RAG. |
| **NVIDIA Nemotron Content Safety NIM** | Classificador dedicado de segurança de texto/multimodal para guardrails. | Inspeção de entradas e saídas dos agentes contra abuso, vazamento e desvios de política. | Atua em conjunto com o **Azure AI Content Safety** e as políticas de runtime do OpenShell. |

### A arquitetura prática: OpenShell Sandbox + Nemotron no Microsoft Foundry

Veja como as peças se encaixam em produção sem expor nenhuma credencial do Azure ao agente:

![Integração Prática: Agentes no OpenShell + NVIDIA Nemotron no Microsoft Foundry](./assets/02-nvidia-openshell-nemotron/diagram-03-openshell-nemotron-foundry-flow.png)
*Figura 3 — Integração ponta a ponta: agente confinado no OpenShell Sandbox (sem chaves locais) chamando modelos NVIDIA Nemotron hospedados no Microsoft Foundry através da allowlist e injeção de segredos do OpenShell Gateway.*

---

## 5. Mão na Massa: testando o confinamento + Nemotron no Foundry

Veja no terminal abaixo o contraste prático entre uma tentativa de exfiltração bloqueada pelo OpenShell (`default-deny`) e uma chamada autorizada ao **NVIDIA Nemotron** no **Microsoft Foundry** com injeção de credenciais fora do sandbox:

![Demo prática: OpenShell bloqueando exfiltração e roteando para Nemotron no Foundry](./assets/02-nvidia-openshell-nemotron/demo-02-openshell-nemotron-terminal.gif)
*Figura 4 — Demonstração prática: Policy Prover validando política, bloqueio automático de egress não autorizado (`default-deny`) e chamada autenticada out-of-band para Nemotron NIM no Microsoft Foundry.*

### 1. Quickstart oficial do OpenShell (Linux / macOS / WSL2)

```bash
curl -LsSf https://raw.githubusercontent.com/ai-openshell/openshell/main/install.sh | sh
openshell sandbox create --name sre-agent
```

### 2. Exemplo conceitual em Python dentro do Sandbox (`examples/openshell_nemotron_foundry.py`)

Repare que o código dentro do sandbox usa o SDK padrão `openai` apontando para o endpoint aprovado, **sem carregar nenhuma chave real do Azure/Foundry nas variáveis de ambiente do container**:

```python
import os
from openai import OpenAI

# O OpenShell Gateway valida o destino na allowlist de egress
# e injeta a credencial real apenas na requisição autorizada.
client = OpenAI(
    base_url=os.environ.get(
        "OPENSHELL_INFERENCE_URL",
        "https://<seu-nemotron-nim>.eastus2.inference.ml.azure.com/v1",
    ),
    api_key=os.environ.get("OPENSHELL_PLACEHOLDER_KEY", "openshell-managed-credential"),
)

response = client.chat.completions.create(
    model=os.environ.get("NEMOTRON_MODEL", "nvidia/nemotron-3-super"),
    messages=[
        {
            "role": "system",
            "content": "Você é um agente SRE/AppSec operando em um sandbox Zero-Trust OpenShell.",
        },
        {
            "role": "user",
            "content": "Liste 3 controles práticos para impedir exfiltração de credenciais em agentes no AKS.",
        },
    ],
    temperature=0.3,
    max_tokens=350,
)

print(response.choices[0].message.content)
```

---

## 6. 3 usos práticos imediatos para levar ao seu time

1. **Coding Agents corporativos sem medo de vazamento:** rodar agentes como Codex, OpenCode ou Copilot CLI sobre repositórios privados em clusters AKS, liberando egress **apenas** para GitHub/GitLab interno, registry de pacotes corporativo e o endpoint Nemotron no Microsoft Foundry.
2. **Triagem automatizada de incidentes SRE (Multi-Agente):** um **UX Agent** leve (rodando **Nemotron Nano**) conversa com o time no Slack/Teams, enquanto um worker isolado no **OpenShell** consulta logs internos e abre PRs de correção auditados com **Nemotron Super/Ultra**.
3. **Pipelines RAG seguros para setores regulados:** usar **Nemotron Parse NIM** para extrair tabelas complexas de documentos sensíveis no Azure, combinando **Nemotron Content Safety** + **Foundry IQ** + confinamento **OpenShell** para garantir que nenhum dado saia da VNet corporativa.

Todo o código e os diagramas desta edição estão abertos no repositório da série:
- **GitHub:** https://github.com/ReiJr/blog-azure-nvidia-ia
- **Blog Hashnode:** https://azure-nvidia-ai.hashnode.dev/

---

## Vamos conversar?

Segurança de agentes é provavelmente o tema que mais vai definir quem consegue ir de piloto para produção em 2026/2027.

Me conta nos comentários:
1. **Hoje, como o seu time isola credenciais e tráfego de rede (egress) quando um agente executa código ou chama APIs?**
2. **Entre o Agent Sandbox no AKS (que vimos na Edição #01) e o runtime open-source NVIDIA OpenShell (CNCF), qual camada faz mais sentido para o cenário da sua empresa hoje?**
3. **Você já testou algum modelo da família NVIDIA Nemotron (Ultra, Super, Nano ou Parse) no Microsoft Foundry?** Como foi a experiência de custo vs. qualidade?

Deixe sua dúvida ou caso real nos comentários — quem sabe ele vira o tema prático da próxima edição!

---

## Fontes e Referências Oficiais

- **GitHub — NVIDIA OpenShell Research Journal:** [https://github.com/NVIDIA/OpenShell-Research](https://github.com/NVIDIA/OpenShell-Research)
- **GitHub — OpenShell Runtime (CNCF / Apache 2.0):** [https://github.com/ai-openshell/openshell](https://github.com/ai-openshell/openshell)
- **NVIDIA Docs — OpenShell Documentation & Architecture:** [https://docs.nvidia.com/openshell/latest/index.html](https://docs.nvidia.com/openshell/latest/index.html)
- **NVIDIA Build — Catálogo de Modelos NVIDIA Nemotron & NIMs:** [https://build.nvidia.com/](https://build.nvidia.com/)
- **Microsoft Azure — Microsoft Foundry (Model Catalog & Agents):** [https://azure.microsoft.com/en-us/products/ai-foundry/](https://azure.microsoft.com/en-us/products/ai-foundry/)
- **Repositório da Série (código, diagramas e templates):** [https://github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia)
