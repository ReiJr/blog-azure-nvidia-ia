# Post de Publicação da Newsletter — Edição #03 (PT-BR)

> **Dica ao colar na caixa de publicação da Newsletter no LinkedIn:** redigite `@Microsoft Azure` e `@NVIDIA` selecionando as páginas oficiais no menu suspenso para ativar as marcações em azul.

---

## Opção 1 — Completa e prática (Recomendada)

Subir o primeiro pod com GPU no AKS é a parte fácil. O susto real costuma chegar na semana seguinte com a fatura e a cegueira operacional: GPUs caras com 15% de VRAM usada, ambientes de dev/staging ligados de madrugada e `kubectl top nodes` sem mostrar compute de GPU, pressão de KV-Cache nem erros de hardware NVIDIA Xid.

Nesta **Edição #03** da newsletter **Azure & NVIDIA AI Engineering**, coloquei lado a lado os 3 caminhos oficiais para operar GPUs @NVIDIA no @Microsoft Azure Kubernetes Service (AKS):
- AKS Managed GPU Pools (baseline gerenciado)
- KAITO (AI Toolchain Operator da CNCF com provisionamento automático + vLLM)
- NVIDIA GPU Operator (criado com `--gpu-driver none` para controle fino de drivers, Time-Slicing e MIG)

O que você encontra na prática dentro desta edição (com tudo aberto no GitHub):
- 5 cenários reais de produção (do Time-Slicing 4x em Dev/QA ao isolamento físico MIG em A100/H100 multi-tenant)
- Observabilidade ponta a ponta com NVIDIA DCGM Exporter + Azure Monitor Managed Prometheus (com keep-list enxuta) e 2 dashboards prontos de FinOps e MIG/SRE no Azure Managed Grafana (incluindo JSON importável)
- A pegadinha clássica do vLLM na regra de VRAM (`vllm:kv_cache_usage_perc` vs. `DCGM_FI_DEV_FB_USED`) e detecção portátil de throttling com `DCGM_FI_DEV_CLOCK_THROTTLE_REASONS`, refinadas direto com feedback real da comunidade no nosso PR #15 no CNCF `kaito-project/kaito-cookbook`
- KEDA scale-to-zero + script CLI open-source em Python (`gpu_finops_audit.py`) para auditar desperdício de GPU em segundos

Todo o laboratório (YAMLs, PromQL, Grafana JSON e CLI FinOps): https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/aks-gpu-kaito-vs-operator

No seu cluster AKS hoje, o que mais destravou redução de custos em GPU: Time-Slicing, MIG ou scale-to-zero? Me conta nos comentários!

#MicrosoftAzure #AKS #NVIDIA #Kubernetes #KAITO #FinOps #SRE #MLOps #AIPlatform #vLLM #Grafana #Prometheus

---

## Opção 2 — Mais curta e direta

Está no ar a **Edição #03** da newsletter **Azure & NVIDIA AI Engineering**!

Desta vez fui direto para uma das maiores dores reais de quem roda IA em produção no @Microsoft Azure Kubernetes Service (AKS) com GPUs @NVIDIA: **como escolher entre AKS Managed GPU Pools, KAITO e NVIDIA GPU Operator sem queimar orçamento nem ficar no escuro em SRE**.

Na edição você encontra:
- Comparativo prático: Managed GPU vs. KAITO (vLLM) vs. GPU Operator (`--gpu-driver none`)
- Time-Slicing em Dev/QA vs. MIG em produção multi-tenant (A100/H100)
- Pipeline completo com DCGM Exporter, Azure Managed Prometheus, alertas de `vllm:kv_cache_usage_perc` / Xid / `DCGM_FI_DEV_CLOCK_THROTTLE_REASONS` e JSON pronto para Azure Managed Grafana
- Auditor FinOps CLI em Python e nosso PR oficial #15 no CNCF `kaito-project/kaito-cookbook`

Código, YAMLs e dashboard abertos no GitHub: https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/aks-gpu-kaito-vs-operator

Boa leitura e me conta nos comentários como vocês monitoram e otimizam GPUs por aí!

#MicrosoftAzure #AKS #NVIDIA #Kubernetes #FinOps #SRE #MLOps #KAITO #OpenSource
