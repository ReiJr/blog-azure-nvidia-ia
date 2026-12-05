---
title: "Hello, World! Bem-vindo à série Azure & NVIDIA AI Engineering (começando por NIM no Azure AI Foundry)"
subtitle: "Como unir engenharia de plataforma, Microsoft Azure AI e aceleração NVIDIA em produção — juntos ou separados."
slug: "hello-world-azure-ai-nvidia-nim-foundry"
tags: ["Azure", "NVIDIA", "AI", "DevOps", "Kubernetes"]
---

![Capa da série Azure & NVIDIA AI Engineering](./assets/00-hello-world/cover-hello-world-azure-nvidia.jpg)
*Capa — Série Azure & NVIDIA AI Engineering: infraestrutura cloud corporativa e aceleração GPU em produção.*

# Hello, World! Bem-vindo à série Azure & NVIDIA AI Engineering

Se você acompanha o ecossistema de Inteligência Artificial em produção, já percebeu uma mudança clara: saímos da fase de *demos* em notebooks e entramos de vez na fase de **Engenharia de Plataforma de IA (AI Platform Engineering)**.

Não basta escolher um bom modelo. Em ambientes corporativos reais, as perguntas difíceis acontecem no dia seguinte ao primeiro protótipo:
- Como servir modelos com **baixa latência** e **alto throughput** sem estourar o orçamento de GPUs?
- Como manter **dados sensíveis dentro do perímetro da empresa** (VNet, Private Link, Entra ID, RBAC)?
- Como operar inferência, agentes e pipelines RAG com a mesma disciplina de **SRE/DevOps** que já aplicamos a microserviços críticos?

É exatamente para responder a essas perguntas — com arquitetura real, código testável e visão de operação — que nasce esta nova série no **Hashnode** (`azure-nvidia-ai.hashnode.dev`), no **GitHub** (`blog-azure-nvidia-ia`) e na **LinkedIn Newsletter**.

---

## Como esta série vai funcionar

Antes de mergulharmos no primeiro tema técnico, vale deixar um combinado claro sobre o formato da série:

> **Nem todo artigo vai falar de Microsoft Azure e NVIDIA ao mesmo tempo.**
>
> Em algumas edições, vamos mergulhar **exclusivamente em serviços de IA da Microsoft no Azure** (como Azure AI Foundry, Azure AI Search, AKS, Azure Container Apps, segurança e FinOps).
> Em outras, o foco será **exclusivamente no stack NVIDIA AI** (como NIM, TensorRT-LLM, NeMo, GPU Operator, Triton e otimização de inferência).
> E, sempre que fizer sentido para produção, vamos **conectar as duas pontas** em arquiteturas ponta a ponta.

![Estrutura Editorial da Série: Azure & NVIDIA AI Engineering](./assets/00-hello-world/diagram-series-tracks.png)
*Figura 1 — Estrutura editorial em três trilhas: conteúdos focados só em Azure AI, só em NVIDIA AI e arquiteturas integradas em produção.*

E para inaugurar a série no melhor estilo **"Hello, World!"**, vamos começar justamente por um dos pontos de encontro mais poderosos entre os dois ecossistemas hoje: **NVIDIA NIM rodando no Microsoft Azure AI Foundry**.

---

## O que é NVIDIA NIM no Azure AI Foundry?

Quando um time decide rodar modelos *open-weights* (como **Meta Llama**, **NVIDIA Nemotron**, **Mistral**) ou modelos customizados/especializados em vez de depender apenas de APIs fechadas, normalmente esbarra em uma montanha de complexidade operacional:
- compilar e ajustar engines de inferência (`TensorRT-LLM`, `vLLM`, `SGLang`, `Triton`);
- casar versões de drivers CUDA, bibliotecas e arquitetura exata da GPU (`A100`, `H100`, `H200`, `L40S`);
- expor APIs padronizadas, métricas Prometheus, health checks e escalabilidade com segurança.

É aí que entra a combinação de duas camadas complementares:

1. **NVIDIA NIM (NVIDIA Inference Microservices):** empacota o modelo + runtime de inferência pré-otimizado dentro de um **container padronizado** que expõe uma **API REST compatível com o padrão OpenAI (`/v1`)**. Você ganha performance próxima do limite do hardware sem precisar se tornar especialista em compilação de kernels CUDA no primeiro dia.
2. **Microsoft Azure AI Foundry:** atua como o **Control Plane corporativo** — oferece o *Model Catalog* para descobrir e provisionar modelos (incluindo NIMs), além de governança, **Microsoft Entra ID**, isolamento de rede (**VNet / Private Link**), avaliações (*Evaluations*), *Prompt Flow* e observabilidade integrada ao **Azure Monitor**.

---

## Arquitetura de Referência

Abaixo está a visão em 4 camadas de como uma aplicação corporativa consome um microserviço **NVIDIA NIM** hospedado no **Azure AI Foundry**:

![Arquitetura de Referência: NVIDIA NIM on Azure AI Foundry](./assets/00-hello-world/architecture-nim-azure-foundry.png)
*Figura 2 — Arquitetura de referência em 4 camadas conectando aplicações OpenAI-compatible ao Azure AI Foundry, containers NVIDIA NIM e computação GPU no Azure.*

No fluxo de execução de uma requisição em tempo real, o caminho fica enxuto e padronizado:

![Fluxo de Requisição em Tempo Real: OpenAI SDK para Azure AI Foundry e NVIDIA NIM](./assets/00-hello-world/diagram-nim-request-flow.png)
*Figura 3 — Fluxo ponta a ponta de uma requisição /v1/chat/completions em streaming com governança no Foundry/APIM e inferência acelerada via TensorRT-LLM.*

---

## Opções de Deploy e Visão de FinOps no Azure

Um dos maiores trunfos dessa arquitetura para quem atua com **SRE / Platform Engineering** é que o mesmo conceito de microserviço NIM se adapta a diferentes níveis de controle operacional no Azure:

| Estratégia de Deploy | Como funciona | GPUs Típicas | Quando escolher |
| :--- | :--- | :--- | :--- |
| **Managed Online Endpoints (Azure AI Foundry)** | Deploy direto pelo *Model Catalog* do Foundry; o Azure gerencia provisionamento, patching e alta disponibilidade sobre GPUs dedicadas. | A100 (80GB), H100, H200 | Times que querem ir para produção rápido com governança corporativa e menos carga operacional de cluster. |
| **AKS + NVIDIA GPU Operator** | Containers NIM implantados via Helm em clusters Azure Kubernetes Service com controle fino de rede, escalonamento e *multi-tenancy*. | NC / ND-series (A100, H100, H200, L40S) | Plataformas que já operam Kubernetes em escala e precisam de controle total de topologia, KEDA, MIG ou ambientes híbridos. |
| **Azure Container Apps (Serverless GPUs)** | Execução de containers com GPUs sob demanda e capacidade de *scale-to-zero*. | GPUs serverless dedicadas | Cargas intermitentes, protótipos avançados ou pipelines em lote onde manter GPU 24x7 não se justifica. |

### Como pensar nos custos (FinOps)

Ao planejar **Managed Compute** no Azure AI Foundry para NVIDIA NIM, o custo normalmente se divide em **duas camadas**:
1. **Infraestrutura Azure (Compute/hora):** horas de GPU dedicada alocadas ao endpoint (variando conforme região, família `A100` / `H100` / `H200` e eventuais reservas).
2. **Licenciamento de Software (NVIDIA AI Enterprise):** os microserviços NIM fazem parte da suíte **NVIDIA AI Enterprise (NVAIE)**, que pode ser contratada sob demanda via **Azure Marketplace** (medição por hora/GPU) ou via modelo **BYOL** (licenciamento corporativo pré-adquirido).

> **Dica de SRE/FinOps:** em ambientes de desenvolvimento e homologação, sempre automatize o *scale-down* ou desligamento dos endpoints fora do horário comercial — uma única H100 esquecida ligada no fim de semana custa muito mais do que qualquer otimização de prompt.

---

## Mão na Massa: "Hello World" com NVIDIA NIM no Azure AI Foundry

Na prática, o que torna o NIM tão agradável para times de engenharia é a **portabilidade da API**. Como o microserviço expõe rotas compatíveis com `/v1/chat/completions`, você usa o **SDK padrão da OpenAI** — trocando apenas `base_url` e `api_key`.

Veja um exemplo prático do fluxo de execução em terminal com streaming de tokens e telemetria básica:

![Demo prática: chamando NVIDIA NIM no Azure AI Foundry](./assets/00-hello-world/demo-nim-azure-foundry.gif)
*Figura 4 — Demonstração prática em terminal chamando um endpoint NVIDIA NIM no Azure AI Foundry via SDK padrão OpenAI com streaming e telemetria de TTFT/throughput.*

### 1. Código Python (`examples/hello_nim_azure.py`)

Instale o SDK padrão:

```bash
pip install openai
```

Configure as variáveis de ambiente com os dados do seu deployment no **Azure AI Foundry**:

```bash
export AZURE_NIM_ENDPOINT_URL="https://<seu-endpoint>.eastus2.inference.ml.azure.com/v1"
export AZURE_NIM_API_KEY="<sua-chave-do-endpoint>"
export NIM_MODEL_NAME="nvidia/llama-3.1-nemotron-70b-instruct"
```

E execute o "Hello World" com streaming e medição de **TTFT** (*Time to First Token*):

```python
import os
import time
from openai import OpenAI

client = OpenAI(
    base_url=os.environ["AZURE_NIM_ENDPOINT_URL"],
    api_key=os.environ["AZURE_NIM_API_KEY"],
)

model_name = os.environ.get("NIM_MODEL_NAME", "nvidia/llama-3.1-nemotron-70b-instruct")
prompt = "Resuma em 3 pontos por que usar NVIDIA NIM no Azure AI Foundry."

start = time.perf_counter()
first_token_time = None

stream = client.chat.completions.create(
    model=model_name,
    messages=[
        {
            "role": "system",
            "content": "Você é um engenheiro especialista em AI Platform, Microsoft Azure e NVIDIA.",
        },
        {"role": "user", "content": prompt},
    ],
    temperature=0.4,
    max_tokens=300,
    stream=True,
)

for chunk in stream:
    delta = chunk.choices[0].delta.content if chunk.choices else None
    if delta:
        if first_token_time is None:
            first_token_time = time.perf_counter() - start
        print(delta, end="", flush=True)

total = time.perf_counter() - start
print(f"\n\n[OK] TTFT: {(first_token_time or 0) * 1000:.0f} ms | Tempo total: {total:.2f} s")
```

### 2. Teste rápido via `curl` (para validação SRE / smoke test)

```bash
curl -sS "$AZURE_NIM_ENDPOINT_URL/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $AZURE_NIM_API_KEY" \
  -d '{
    "model": "nvidia/llama-3.1-nemotron-70b-instruct",
    "messages": [
      {"role": "user", "content": "Responda apenas: NIM on Azure AI Foundry online!"}
    ],
    "max_tokens": 30
  }'
```

Repare no detalhe arquitetural mais importante aqui: **o seu código da aplicação não fica preso a um único fornecedor de modelo**. Você pode rotear tráfego entre Azure OpenAI, modelos *open-weights* em NVIDIA NIM no Foundry ou um cluster AKS próprio mantendo o mesmo contrato `/v1`.

---

## O que vem nos próximos artigos da série?

Este foi apenas o ponto de partida. Nos próximos capítulos (alternando entre aprofundamentos dedicados só a **Azure AI**, só a **NVIDIA AI**, e arquiteturas integradas), vamos explorar temas práticos como:

1. **Azure AI Foundry na prática:** estrutura de projetos, segurança com Private Link, avaliações automatizadas e governança.
2. **AKS + NVIDIA GPU Operator:** provisionando GPUs no Kubernetes do zero, particionamento com MIG e observabilidade com DCGM Exporter + Prometheus/Grafana.
3. **RAG Corporativo:** conectando **Azure AI Search** com embeddings e rerankers **NVIDIA NeMo Retriever / NIM**.
4. **FinOps e Performance de Inferência:** entendendo TTFT, TPOT, *batching*, quantização (FP8/INT4) e dimensionamento real de GPUs na nuvem.

Todo o código, diagramas e histórico desta série ficam abertos no repositório:
- **GitHub:** https://github.com/ReiJr/blog-azure-nvidia-ia
- **Blog Hashnode:** https://azure-nvidia-ai.hashnode.dev/

---

## Vamos conversar?

Quero construir esta série junto com quem está enfrentando esses desafios no dia a dia de engenharia, arquitetura e operação.

Me conta nos comentários (ou me chama por mensagem):
1. **No seu cenário atual, qual é o maior gargalo ao levar IA para produção:** custo de GPU, latência/performance, segurança/governança de dados ou complexidade de operação?
2. **Você já testou o Azure AI Foundry ou microserviços NVIDIA NIM?** Como foi a experiência?
3. **Qual tema você gostaria de ver primeiro no próximo artigo:** um *deep dive* focado em **Azure AI Foundry**, um guia prático de **AKS + NVIDIA GPU Operator** ou **RAG corporativo com Azure AI Search + NIM**?

Deixe sua dúvida ou sugestão aqui embaixo — ela pode virar o tema da próxima edição!

---

## Fontes e Referências Oficiais

- **Microsoft Learn — Azure AI Foundry (Documentação Oficial):** [https://learn.microsoft.com/en-us/azure/ai-foundry/](https://learn.microsoft.com/en-us/azure/ai-foundry/)
- **Microsoft Learn — GPUs no Azure Kubernetes Service (AKS):** [https://learn.microsoft.com/en-us/azure/aks/gpu-cluster](https://learn.microsoft.com/en-us/azure/aks/gpu-cluster)
- **Microsoft Learn — Serverless GPUs no Azure Container Apps:** [https://learn.microsoft.com/en-us/azure/container-apps/gpu-serverless-overview](https://learn.microsoft.com/en-us/azure/container-apps/gpu-serverless-overview)
- **NVIDIA Docs — NVIDIA NIM Microservices Overview:** [https://docs.nvidia.com/nim/index.html](https://docs.nvidia.com/nim/index.html)
- **NVIDIA Docs — NVIDIA NIM for Large Language Models (API OpenAI-compatible & TensorRT-LLM):** [https://docs.nvidia.com/nim/large-language-models/latest/introduction.html](https://docs.nvidia.com/nim/large-language-models/latest/introduction.html)
- **NVIDIA Docs — NVIDIA GPU Operator para Kubernetes:** [https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/index.html](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/index.html)
- **NVIDIA Build — Catálogo de Modelos e NIMs:** [https://build.nvidia.com/](https://build.nvidia.com/)
- **Repositório da Série (código, diagramas e templates):** [https://github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia)
