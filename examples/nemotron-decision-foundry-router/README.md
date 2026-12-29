# Confidence-Aware Agentic Gateway: NVIDIA Nemotron 3.5 Decision + Microsoft Foundry

Executable reference blueprint accompanying **Special Edition #02** of the **Azure & NVIDIA AI Engineering** series.

This lab demonstrates how to place **NVIDIA Nemotron 3.5 Decision (8B)** — an open-weight, non-generative single-pass decision model — in front of **Microsoft Foundry** (`gpt-4.1-mini` / `gpt-4.1`) to solve 4 high-frequency routing & safety decisions simultaneously in **Fast Mode (~18 ms median on RTX PRO 6000)** before spending frontier LLM tokens:

1. **Specialist / Tool Routing (`choice`):** selects `deterministic_mcp`, `obs_sentinel`, `release_captain`, `feature_governor`, or `incident_triage`.
2. **FinOps Model Tiering (`choice`):** routes to **zero-LLM deterministic MCP**, **Foundry `gpt-4.1-mini`**, or **Foundry `gpt-4.1`**.
3. **Security Guardrail (`noul`):** flags prompt-injection / data-exfiltration attempts before any tool or LLM executes.
4. **Confidence-Aware HITL Escalation (`noul` + calibrated probability):** automatically escalates low-confidence decisions (`confidence < 0.85`) or production mutations to frontier reasoning / human approval.

## Files in this directory
- `gateway.py`: runnable Python gateway supporting:
  - `--backend nim` (hosted NVIDIA Build NIM API `https://integrate.api.nvidia.com/v1/systemone`)
  - `--backend vllm` (self-hosted `vllm/vllm-openai:nemotron-3.5-decision-8b`)
  - `--backend simulate` (deterministic calibrated simulator so you can test locally with zero GPU)
  - `--foundry-live` (executes the routed request live against your **Microsoft Foundry** deployment using `DefaultAzureCredential` / Entra ID RBAC — zero API keys!)
- `colab_nemotron_3_5_decision_l4.ipynb`: ready-to-run Google Colab notebook for running `nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16` directly on a single **NVIDIA L4 (22 GB VRAM)** using `transformers>=5.23.0`.
- `k8s-vllm-nemotron-decision.yaml`: AKS / Kubernetes manifest to self-host Nemotron 3.5 Decision via vLLM on a single 24 GB+ GPU node for strict data-residency scenarios.

## Quickstart

### 1. Local zero-GPU demo (deterministic Nemotron simulator + dry-run Foundry)
```bash
python examples/nemotron-decision-foundry-router/gateway.py --backend simulate
```

### 2. Live Microsoft Foundry execution (Entra ID RBAC, zero API keys)
```bash
pip install openai azure-identity requests
az login
export AZURE_FOUNDRY_OPENAI_ENDPOINT="https://<your-foundry>.cognitiveservices.azure.com/openai/v1/"
python examples/nemotron-decision-foundry-router/gateway.py --backend simulate --foundry-live
```

### 3. Full live end-to-end (NVIDIA NIM `/v1/systemone` + Live Microsoft Foundry)
```bash
export NVIDIA_API_KEY="nvapi-..."
export AZURE_FOUNDRY_OPENAI_ENDPOINT="https://<your-foundry>.cognitiveservices.azure.com/openai/v1/"
python examples/nemotron-decision-foundry-router/gateway.py --backend nim --foundry-live
```

### 4. Self-host Nemotron 3.5 Decision via vLLM (Docker or AKS)
```bash
docker run --rm --gpus all --shm-size=1g -p 127.0.0.1:8000:8000 \
  vllm/vllm-openai:nemotron-3.5-decision-8b \
  nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16 \
  --host 0.0.0.0 --port 8000 --dtype bfloat16 \
  --max-model-len 32768 --max-num-batched-tokens 32768

python examples/nemotron-decision-foundry-router/gateway.py --backend vllm --foundry-live
```
