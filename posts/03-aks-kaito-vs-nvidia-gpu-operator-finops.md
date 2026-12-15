---
title: "AKS + KAITO vs. NVIDIA GPU Operator: FinOps de GPUs, MIG/Time-Slicing e Observabilidade DCGM na prática"
subtitle: "Como escolher entre pools GPU gerenciados, KAITO (AI Toolchain Operator) e NVIDIA GPU Operator no AKS — com 5 cenários reais, alertas PromQL, Azure Managed Grafana, KEDA scale-to-zero e código open-source."
slug: "aks-kaito-vs-nvidia-gpu-operator-finops-mig-dcgm"
tags: ["Azure", "AKS", "NVIDIA", "Kubernetes", "FinOps"]
---

![Capa da Edição #03 — AKS + KAITO vs. NVIDIA GPU Operator: FinOps, MIG, Time-Slicing e Observabilidade DCGM](./assets/03-aks-kaito-vs-gpu-operator/cover-03-aks-kaito-vs-gpu-operator.jpg)
*Capa — Edição #03 (Trilha Integrada Azure AKS + NVIDIA): orquestração de GPUs no Kubernetes, particionamento físico MIG, Time-Slicing e telemetria FinOps com DCGM.*

# AKS + KAITO vs. NVIDIA GPU Operator: FinOps de GPUs, MIG/Time-Slicing e Observabilidade DCGM na prática

Uma das descobertas mais rápidas — e mais caras — de qualquer time que leva modelos de IA *open-weights* ou agentes customizados para o **Azure Kubernetes Service (AKS)** é que **subir o primeiro pod com GPU é a parte fácil**. O problema real começa na semana seguinte, quando a fatura chega e o time descobre três dores clássicas de plataforma:

1. **GPUs gigantes rodando com 15% de VRAM usada** porque o Kubernetes, por padrão, aloca a GPU inteira no modelo 1:1 (*1 Pod = 1 GPU física*);
2. **Ambientes de Dev e Staging queimando milhares de dólares à noite e nos finais de semana** sem *scale-to-zero*;
3. **Cegueira operacional (SRE/FinOps):** `kubectl top nodes` não enxerga utilização de compute da GPU, pressão de VRAM (*KV-Cache*), temperatura nem erros silenciosos de hardware (**NVIDIA Xid**).

Nesta **Edição #03**, vamos colocar lado a lado os **3 caminhos oficiais para operar GPUs NVIDIA no AKS** — **AKS Managed GPU Pools**, **KAITO (AI Toolchain Operator)** e **NVIDIA GPU Operator** — e percorrer **5 situações reais de produção**, com manifestos YAML, queries PromQL, KEDA *scale-to-zero* e um **auditor CLI FinOps em Python** prontos no nosso repositório.

---

## 1. Os 3 caminhos para rodar GPUs NVIDIA no AKS (e quando combinar)

Muita gente trata **KAITO** e **NVIDIA GPU Operator** como concorrentes diretos, mas eles atacam camadas diferentes da pilha de plataforma:

![3 Caminhos para Operar GPUs NVIDIA no AKS: Managed Pool vs. KAITO vs. NVIDIA GPU Operator](./assets/03-aks-kaito-vs-gpu-operator/diagram-01-aks-gpu-decision-architecture.png)
*Figura 1 — Comparativo arquitetural das três abordagens no AKS: do pool gerenciado baseline até o provisionamento declarativo de LLMs com KAITO (CNCF) e o controle granular de driver/sharing com o NVIDIA GPU Operator.*

### Resumo executivo de decisão

| Critério | AKS Managed GPU Pool | KAITO (AI Toolchain Operator — CNCF) | NVIDIA GPU Operator (`--gpu-driver none`) |
| :--- | :--- | :--- | :--- |
| **Foco Principal** | Infraestrutura GPU gerenciada com esforço operacional mínimo. | Subir inferência LLM (**vLLM**), fine-tuning LoRA e RAG via CRD `Workspace`. | Controle total do ciclo de vida NVIDIA: drivers, container toolkit, MIG dinâmico, Time-Slicing e base para NIM. |
| **Provisionamento de Nós** | Manual / Cluster Autoscaler tradicional por node pool. | **Automático via Karpenter / NAP** com base na memória estimada do modelo. | Node pool dedicado criado com `--gpu-driver none` + gestão via `ClusterPolicy`. |
| **GPU Sharing (FinOps)** | Apenas 1:1 ou perfil MIG estático na criação do pool. | Focado em alocar a(s) GPU(s) necessárias para o modelo/preset. | **Completo:** Time-Slicing configurável (dev/QA) e MIG dinâmico `single`/`mixed` (prod). |
| **Observabilidade DCGM** | Nativa no pool gerenciado + scrape via `ama-metrics`. | Integra com Prometheus/DCGM + métricas nativas do **vLLM**. | `dcgm-exporter` altamente customizável (métricas por Pod e fatia MIG). |
| **Quando escolher** | 1 Pod = 1 GPU inteira sem customização de driver. | Time enxuto que precisa servir Phi-4, Llama, Qwen ou Mistral em minutos. | Plataforma AI multi-tenant com metas agressivas de FinOps e governança de driver/CUDA. |

> **Dica de arquitetura:** você **não precisa escolher apenas um para o cluster inteiro**. Em plataformas maduras de AKS, é perfeitamente válido usar **KAITO** para servir LLMs *open-weights* rapidamente em um conjunto de nós e **NVIDIA GPU Operator** em pools dedicados de alta densidade (Time-Slicing em dev/QA ou MIG em produção multi-tenant).

---

## 2. Situação Real #1 — Time enxuto precisando subir um LLM Open-Weight em minutos (KAITO)

**Contexto:** sua squad de produto precisa validar um modelo aberto (como **Phi-4 Mini**, **Llama** ou **Qwen**) dentro da VNet corporativa, sem expor dados sensíveis a APIs externas e sem passar dias montando Dockerfile, CUDA, engine vLLM e Node Pools manualmente.

Com o **KAITO** habilitado como add-on gerenciado no AKS:

```bash
az aks update \
  --resource-group rg-ai-platform \
  --name aks-ai-prod \
  --enable-ai-toolchain-operator
```

Em vez de escrever dezenas de manifestos, você declara um único recurso `Workspace` (`kaito.sh/v1beta1`) e — para produção — acopla um `ConfigMap` de tuning do **vLLM** ativando **Prefix Caching** e controlando `gpu-memory-utilization` para evitar OOM de *KV-Cache*:

```yaml
# examples/aks-gpu-kaito-vs-operator/01-kaito/workspace-custom-vllm-tuning.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: vllm-finops-inference-params
  namespace: ai-inference
data:
  inference_config.yaml: |
    vllm:
      max-model-len: 16384
      gpu-memory-utilization: 0.88
      enable-prefix-caching: true
      max-num-seqs: 64
      dtype: bfloat16
---
apiVersion: kaito.sh/v1beta1
kind: Workspace
metadata:
  name: workspace-phi-4-mini-tuned
  namespace: ai-inference
  labels:
    finops.azure-nvidia.io/owner: platform-ai
    finops.azure-nvidia.io/cost-center: genai-core
resource:
  instanceType: "Standard_NC24ads_A100_v4"
  count: 1
  labelSelector:
    matchLabels:
      apps: phi-4-mini-tuned
inference:
  preset:
    name: "microsoft/Phi-4-mini-instruct"
  config: "vllm-finops-inference-params"
```

**O que acontece nos bastidores:** o controller do KAITO calcula a demanda do modelo, aciona o provisionador de nós (**Karpenter / NAP**), inicializa o servidor **vLLM** com *PagedAttention* e expõe um Service interno compatível com a API OpenAI (`/v1/chat/completions`).

---

## 3. Situações Reais #2 e #3 — Time-Slicing em Dev/QA vs. MIG em Produção Multi-Tenant

Agora imagine outra cena muito comum: você tem uma **A100 80GB** rodando um classificador de *guardrail* que consome apenas **8 GB de VRAM** — ou um time de 4 engenheiros em Dev precisando rodar notebooks e embeddings ao mesmo tempo em uma **T4**.

Alocar 1 GPU física para cada pod explode o orçamento. Mas escolher a técnica errada de compartilhamento pode derrubar produção. Veja a diferença física dentro da placa:

![Estratégias de Alocação GPU no AKS: Dedicada vs. Time-Slicing vs. MIG](./assets/03-aks-kaito-vs-gpu-operator/diagram-02-gpu-sharing-mig-vs-timeslicing.png)
*Figura 2 — Comparação interna de VRAM e Streaming Multiprocessors (SMs): desperdício da alocação 1:1, compartilhamento temporal sem isolamento de memória (Time-Slicing) e isolamento físico em silício (MIG).*

### Regra de ouro antes de instalar o NVIDIA GPU Operator no AKS

Se você quer usar o **NVIDIA GPU Operator** para controlar **Time-Slicing** ou perfis **MIG dinâmicos**, **sempre crie o node pool com `--gpu-driver none`**. Esse detalhe simples evita um dos problemas de *troubleshooting* mais comuns no AKS (conflito entre o driver pré-instalado na imagem do nó e o `driver-daemonset` do GPU Operator):

```bash
# 1. Node pool sem drivers gerenciados pelo AKS
az aks nodepool add \
  --resource-group rg-ai-platform \
  --cluster-name aks-ai-prod \
  --name gput4dev \
  --node-count 1 \
  --node-vm-size Standard_NC4as_T4_v3 \
  --node-taints sku=gpu:NoSchedule \
  --gpu-driver none

# 2. Instalar NVIDIA GPU Operator via Helm
helm repo add nvidia https://helm.ngc.nvidia.com/nvidia
helm repo update

helm install gpu-operator nvidia/gpu-operator \
  --namespace gpu-operator \
  --create-namespace \
  --wait
```

### Situação Real #2 — Consolidando Dev/QA com Time-Slicing (até 75% menos VMs)

Em ambientes não-produtivos (ou cargas leves/intermitentes como embeddings em batch), configuramos **4 réplicas lógicas por GPU física** (`examples/aks-gpu-kaito-vs-operator/02-gpu-operator/time-slicing-config.yaml`):

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: time-slicing-config
  namespace: gpu-operator
data:
  any: |-
    version: v1
    flags:
      migStrategy: none
    sharing:
      timeSlicing:
        renameByDefault: false
        failRequestsGreaterThanOne: true
        resources:
          - name: nvidia.com/gpu
            replicas: 4
```

Aplicamos o patch na `ClusterPolicy`:

```bash
kubectl apply -f examples/aks-gpu-kaito-vs-operator/02-gpu-operator/time-slicing-config.yaml

kubectl patch clusterpolicies.nvidia.com/cluster-policy \
  --type merge \
  -p '{"spec": {"devicePlugin": {"config": {"name": "time-slicing-config", "default": "any"}}}}'
```

> **Cuidado SRE:** `failRequestsGreaterThanOne: true` impede que um único pod peça `nvidia.com/gpu: 2` em uma placa fatiada por Time-Slicing (o que geraria comportamento inesperado). E lembre-se: **não use Time-Slicing para workloads críticos multi-tenant**, pois um pod vazando VRAM derruba os vizinhos.

### Situação Real #3 — Produção Multi-Tenant com Isolamento Físico (MIG `mixed` em A100/H100)

Quando **SLA previsível, compliance e isolamento real** são obrigatórios (ex.: bancos, saúde, SaaS B2B), entramos com **MIG (Multi-Instance GPU)**. Em uma única **A100 80GB** configurada com `nvidia.com/mig.config=all-balanced`, particionamos o silício fisicamente em fatias com **SMs, cache L2 e VRAM dedicados**:

- **2x `nvidia.com/mig-1g.10gb`** -> *Content Safety NIM* (guardrail) + serviço de *Embeddings*
- **1x `nvidia.com/mig-2g.20gb`** -> *Nemotron Nano* para triagem/roteamento rápido
- **1x `nvidia.com/mig-3g.40gb`** -> *LLM RAG Principal* em produção

No manifesto do pod, você solicita exatamente a partição física desejada (`examples/aks-gpu-kaito-vs-operator/02-gpu-operator/mig-mixed-workload-example.yaml`):

```yaml
resources:
  limits:
    nvidia.com/mig-1g.10gb: 1   # 10 GB VRAM + SMs fisicamente isolados (zero noisy neighbor)
    memory: "16Gi"
    cpu: "4"
```

---

## 4. Situação Real #4 — Observabilidade SRE & FinOps com DCGM + Azure Managed Prometheus

Sem telemetria de GPU por pod/namespace, qualquer discussão de FinOps vira achismo. A peça-chave aqui é conectar o **NVIDIA DCGM Exporter** diretamente ao **Azure Monitor Managed Service for Prometheus** e ao **Azure Managed Grafana**:

![Pipeline End-to-End: NVIDIA DCGM -> Azure Managed Prometheus -> Grafana, Alertas e Ação FinOps](./assets/03-aks-kaito-vs-gpu-operator/diagram-03-dcgm-finops-observability-pipeline.png)
*Figura 3 — Pipeline completo de observabilidade e FinOps no AKS: coleta filtrada via ama-metrics, alertas PromQL de ociosidade/VRAM/Xid e ação automática de scale-to-zero com KEDA + Karpenter/NAP.*

### Passo 1 — Habilitar o scrape do `dcgm-exporter` com keep-list (evitando explosão de custo de métricas!)

No namespace `kube-system`, aplicamos o `ama-metrics-settings-configmap` (`examples/aks-gpu-kaito-vs-operator/03-observability-finops/ama-metrics-dcgm-configmap.yaml`):

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: ama-metrics-settings-configmap
  namespace: kube-system
data:
  schema-version: v1
  config-version: ver1
  default-scrape-settings-enabled: |-
    dcgmexporter = true
  default-targets-metrics-keep-list: |-
    dcgmexporter = "DCGM_FI_DEV_GPU_UTIL|DCGM_FI_DEV_MEM_COPY_UTIL|DCGM_FI_DEV_FB_USED|DCGM_FI_DEV_FB_FREE|DCGM_FI_DEV_GPU_TEMP|DCGM_FI_DEV_POWER_USAGE|DCGM_FI_DEV_XID_ERRORS|DCGM_FI_DEV_CLOCK_THROTTLE_REASONS|DCGM_FI_PROF_GR_ENGINE_ACTIVE"
  default-targets-scrape-interval-settings: |-
    dcgmexporter = "30s"
```

### Passo 2 — As 4 queries PromQL que todo time de AI Platform precisa em produção

Todas estão prontas em formato `PrometheusRule` em `examples/aks-gpu-kaito-vs-operator/03-observability-finops/prometheus-gpu-finops-alerts.yaml`:

1. **GPU ociosa queimando orçamento (FinOps):**
   ```promql
   avg by (node, gpu, modelName) (DCGM_FI_DEV_GPU_UTIL) < 5
   ```
   *(Disparar se ficar > 30 min assim -> candidata imediata a KEDA scale-to-zero.)*

2. **GPU cara subutilizada em VRAM (candidata a MIG/Time-Slicing):**
   ```promql
   (DCGM_FI_DEV_FB_USED / (DCGM_FI_DEV_FB_USED + DCGM_FI_DEV_FB_FREE)) < 0.25
   and on(node, gpu) DCGM_FI_DEV_GPU_UTIL > 5
   ```

3. **Saturação crítica de VRAM / KV-Cache (SRE):**
   ```promql
   # Para workloads gerais (não-vLLM):
   (DCGM_FI_DEV_FB_USED / (DCGM_FI_DEV_FB_USED + DCGM_FI_DEV_FB_FREE)) > 0.92

   # Para workloads vLLM / KAITO (dica de ouro de produção!):
   avg by (namespace, pod) (vllm:kv_cache_usage_perc) > 0.90
   ```
   *(Atenção: o **vLLM pré-aloca** a memória da GPU até `gpu-memory-utilization` na inicialização! Por isso, em pods vLLM saudáveis, `DCGM_FI_DEV_FB_USED` fica colado em 88–90% mesmo sem carga. Use `vllm:kv_cache_usage_perc` para medir pressão real de KV-Cache, e combine `DCGM_FI_DEV_GPU_UTIL < 5` com `vllm:num_requests_running == 0` para diferenciar uma GPU **carregada e ociosa** de uma GPU **vazia**.)*

4. **Erro de hardware / driver NVIDIA Xid e Throttling portátil (SRE preventivo):**
   ```promql
   increase(DCGM_FI_DEV_XID_ERRORS[5m]) > 0
   ```
   *(Erros Xid costumam anteceder falhas intermitentes de inferência — acione `kubectl cordon` + `drain` preventivo do nó. E, para detectar thermal/hardware throttling de forma portátil entre SKUs T4, A100 e H100, use o bitmask `DCGM_FI_DEV_CLOCK_THROTTLE_REASONS` em vez de depender só de um limite fixo de temperatura em °C.)*

### Passo 3 — Visualizando FinOps e Saúde MIG no Azure Managed Grafana

Métricas soltas no Prometheus ainda não convencem diretoria nem aceleram tomada de decisão no plantão. Por isso, incluímos no repositório um **Dashboard JSON pronto para importar no Azure Managed Grafana** (`examples/aks-gpu-kaito-vs-operator/03-observability-finops/grafana-aks-gpu-finops-dashboard.json`), estruturado em duas visões complementares:

1. **Visão Executiva FinOps (Custo, Ociosidade e Economia Potencial):** mostra em uma única tela o gasto mensal estimado por node pool, o *flatline* de GPUs ociosas (`< 5%`), a taxa de VRAM alocada e a recomendação arquitetural por SKU:

![Azure Managed Grafana — Dashboard de FinOps para GPUs NVIDIA no AKS](./assets/03-aks-kaito-vs-gpu-operator/grafana-01-finops-overview-dashboard.png)
*Figura 4 — Dashboard FinOps no Azure Managed Grafana: visão consolidada de gasto mensal, potencial de economia (30,6%), séries temporais de `DCGM_FI_DEV_GPU_UTIL` em 24h destacando nós ociosos e plano de ação por pool.*

2. **Visão de Engenharia MIG & Confiabilidade SRE:** quebra a utilização por **partição física MIG (`GPU_I_PROFILE`)**, acompanha a saturação do *KV-Cache*/VRAM frente ao limite crítico de 92%, monitora temperatura (°C) e lista os alertas ativos do `PrometheusRule`:

![Azure Managed Grafana — Dashboard de Partições MIG e Confiabilidade SRE](./assets/03-aks-kaito-vs-gpu-operator/grafana-02-mig-sre-health-dashboard.png)
*Figura 5 — Dashboard MIG & SRE no Azure Managed Grafana: 4 serviços de produção isolados em fatias MIG na mesma A100 80GB, pressão de VRAM em H100 cruzando o threshold de 92% e alertas ativos de Xid/OOM/FinOps.*

> **Como importar no seu Azure Managed Grafana:** abra **Dashboards → New → Import**, faça upload do arquivo `grafana-aks-gpu-finops-dashboard.json` e selecione o seu data source do **Azure Monitor Managed Service for Prometheus**.

---

## 5. Situação Real #5 — Scale-to-Zero com KEDA + Auditoria FinOps Automatizada

Em workloads internos (copilotos de expediente comercial, pipelines de staging ou processamento noturno), deixar uma **A100 (~US$ 2.679/mês)** ou **H100 (~US$ 5.095/mês)** ligada 24x7 desperdiça até **70% do budget**.

Combinando **KEDA** (lendo métricas `vllm:num_requests_running + vllm:num_requests_waiting` do Prometheus com `idleReplicaCount: 0` e `cooldownPeriod: 900`) ao **Cluster Autoscaler / Karpenter (NAP)**, os pods zeram fora de uso e a VM GPU é desalocada automaticamente (`examples/aks-gpu-kaito-vs-operator/03-observability-finops/keda-scale-to-zero-gpu.yaml`).

### Mão na Massa: rodando o Auditor FinOps & SRE localmente

Criamos um script CLI open-source em Python (`examples/aks-gpu-kaito-vs-operator/04-finops-calculator/gpu_finops_audit.py`) que lê o Prometheus / Azure Managed Prometheus real (ou roda com `--demo` sem precisar provisionar nenhuma GPU) e cruza **DCGM + SKUs Azure** para apontar exatamente onde há dinheiro parado ou risco de incidente:

![Demo prática no terminal: KAITO Workspace + DCGM + Auditor FinOps & SRE em Python](./assets/03-aks-kaito-vs-gpu-operator/demo-03-gpu-finops-audit-terminal.gif)
*Figura 6 — Execução real do auditor CLI (`gpu_finops_audit.py --demo`): identifica automaticamente Time-Slicing em Dev, scale-to-zero em Staging KAITO, particionamento MIG em A100 de produção e alerta crítico de Xid/VRAM em H100 — encontrando 30,6% de economia mensal potencial.*

Para testar na sua máquina em 5 segundos:

```bash
git clone https://github.com/ReiJr/blog-azure-nvidia-ia.git
cd blog-azure-nvidia-ia
python examples/aks-gpu-kaito-vs-operator/04-finops-calculator/gpu_finops_audit.py --demo
```

E para auditar seu cluster AKS real (gerando até tabela Markdown pronta para relatório executivo com `--markdown`):

```bash
python examples/aks-gpu-kaito-vs-operator/04-finops-calculator/gpu_finops_audit.py \
  --prometheus-url "https://<seu-workspace>.prometheus.monitor.azure.com" \
  --bearer-token "$AZURE_PROM_TOKEN" \
  --markdown
```

---

## 6. De artigo para contribuição Open Source na comunidade

Uma meta importante desta série é não ficar só na teoria: **parte dos manifestos, regras PromQL, dashboard Grafana e o auditor CLI desta edição já foram submetidos oficialmente como contribuição aberta à comunidade CNCF / Microsoft AKS** no repositório **`kaito-project/kaito-cookbook`** ([Issue #14](https://github.com/kaito-project/kaito-cookbook/issues/14) e [PR #15](https://github.com/kaito-project/kaito-cookbook/pull/15)) — já incorporando feedback real da comunidade sobre pré-alocação de KV-Cache no vLLM e throttling portátil via `DCGM_FI_DEV_CLOCK_THROTTLE_REASONS`.

Todos os manifestos, alertas, dashboard Grafana, scripts e o guia de testes estão abertos no repositório:
- **PR oficial no KAITO Cookbook (CNCF):** [https://github.com/kaito-project/kaito-cookbook/pull/15](https://github.com/kaito-project/kaito-cookbook/pull/15)
- **Laboratório completo desta edição:** [examples/aks-gpu-kaito-vs-operator](https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/aks-gpu-kaito-vs-operator)
- **Repositório da Série:** [https://github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia)
- **Blog Hashnode:** [https://azure-nvidia-ai.hashnode.dev/](https://azure-nvidia-ai.hashnode.dev/)

---

## Vamos conversar?

Operar GPUs no Kubernetes é onde **AI Engineering** encontra a realidade dura de **SRE e FinOps**.

Me conta nos comentários:
1. **No seu cluster AKS hoje, você usa pools GPU gerenciados, KAITO ou NVIDIA GPU Operator?** Já tropeçou no conflito de drivers (`--gpu-driver none`)?
2. **Qual técnica mais destravou redução de custos no seu time:** Time-Slicing, MIG ou scale-to-zero com KEDA/Karpenter?
3. **Na Edição #04, vamos entrar de cabeça em Hosted Agents no BYO-AKS com Agent Sandbox (Kata microVMs) + Pod Snapshot.** Qual dor operacional ou de rede privada você mais quer ver testada lá?

Deixe sua experiência ou dúvida nos comentários!

---

## Fontes e Referências Oficiais

- **Microsoft Learn — Deploy AI models on AKS with the AI toolchain operator add-on (KAITO):** [https://learn.microsoft.com/en-us/azure/aks/ai-toolchain-operator](https://learn.microsoft.com/en-us/azure/aks/ai-toolchain-operator)
- **GitHub CNCF — KAITO (Kubernetes AI Toolchain Operator):** [https://github.com/kaito-project/kaito](https://github.com/kaito-project/kaito)
- **Microsoft Learn — Use GPUs on Azure Kubernetes Service (AKS):** [https://learn.microsoft.com/en-us/azure/aks/gpu-cluster](https://learn.microsoft.com/en-us/azure/aks/gpu-cluster)
- **Microsoft Learn — Configure scraping in Azure Monitor Managed Prometheus (`ama-metrics-settings-configmap` / DCGM):** [https://learn.microsoft.com/en-us/azure/azure-monitor/containers/prometheus-metrics-scrape-configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/containers/prometheus-metrics-scrape-configuration)
- **Microsoft Learn — Create a Multi-Instance GPU (MIG) node pool on AKS:** [https://learn.microsoft.com/en-us/azure/aks/gpu-multi-instance](https://learn.microsoft.com/en-us/azure/aks/gpu-multi-instance)
- **NVIDIA Docs — NVIDIA GPU Operator (Time-Slicing & MIG on Kubernetes):** [https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/index.html](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/index.html)
- **GitHub — NVIDIA DCGM Exporter:** [https://github.com/NVIDIA/dcgm-exporter](https://github.com/NVIDIA/dcgm-exporter)
- **Repositório da Série (código, YAMLs, alertas PromQL e auditor FinOps):** [https://github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia)
