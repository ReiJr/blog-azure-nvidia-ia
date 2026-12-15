---
title: "[Special Edition] Building Open Agent Skills for Microsoft Azure AI + NVIDIA (Antigravity, Gemini CLI & Cross-Agent Demos)"
subtitle: "How we contributed Gemini CLI & Google Antigravity support to NVIDIA/skills, hardened KAITO AKS GPU FinOps upstream, and built ReiJr/azure-nvidia-ai-skills — with hands-on demos."
slug: "special-edition-open-agent-skills-azure-ai-nvidia-antigravity-gemini"
status: "draft"
tags: ["Azure", "NVIDIA", "AI Agents", "Kubernetes", "Open Source"]
---

![Special Edition Cover — Cross-Agent Skills & Plugin Pack for Microsoft Azure AI and NVIDIA](./assets/extra-01-agent-skills/cover-extra-01-agent-skills.jpg)
*Cover — Special Edition (English): Open-source Agent Skills and cross-agent plugins bridging Microsoft Azure AI, NVIDIA GPU engineering, Google Antigravity, Gemini CLI, GitHub Copilot, Claude Code, and Cursor.*

# [Special Edition] Building Open Agent Skills for Microsoft Azure AI + NVIDIA (Antigravity, Gemini CLI & Cross-Agent Demos)

While the regular editions of **Azure & NVIDIA AI Engineering** are written in Portuguese for the LATAM/Brazilian engineering community, this **Special Edition** is written in **English** to share an open-source milestone we just built in public with the global **Microsoft Azure, CNCF KAITO, NVIDIA, and AI Coding Agents** communities.

Over the past few days, while exploring NVIDIA's official [`NVIDIA/skills`](https://github.com/NVIDIA/skills) repository alongside Microsoft's [`microsoft/skills`](https://github.com/microsoft/skills) and [`MicrosoftDocs/Agent-Skills`](https://github.com/MicrosoftDocs/Agent-Skills), two real-world gaps jumped out immediately:

1. **`NVIDIA/skills` had no docs or plugin roadmap for Gemini CLI or Google Antigravity.** The Quickstart covered Claude Code, Codex, Cursor, OpenClaw, and Hermes, even though the underlying `skills` CLI already supports `--agent gemini-cli` and `--agent antigravity` cleanly out of the box.
2. **Nobody had published an open-source Agent Skills pack focused on the intersection of Microsoft Azure AI + NVIDIA.** NVIDIA's catalog focuses on NVIDIA products; Microsoft's catalogs focus on Azure. Yet in real enterprise environments, platform engineers run **AKS + KAITO + NVIDIA GPU Operator**, deploy **NVIDIA NIM & Nemotron on Microsoft Foundry**, and confine autonomous agents with **NVIDIA OpenShell + AKS Agent Sandbox**.

Instead of just writing about those gaps, we decided to **contribute upstream and ship an open-source skill pack** that works across six AI coding agents.

---

## 1. What We Built & Contributed Upstream

Here is how the three pieces fit together across the ecosystem:

![Bridging the Gap Between Microsoft Azure AI, NVIDIA, and Agent Ecosystems](./assets/extra-01-agent-skills/diagram-02-open-source-ecosystem-contributions.png)
*Figure 1 — Three coordinated open-source contributions: upstream Gemini CLI & Antigravity docs/plugin RFC in `NVIDIA/skills`, a production-hardened AKS DCGM & FinOps recipe in CNCF `kaito-project/kaito-cookbook`, and the new cross-agent `ReiJr/azure-nvidia-ai-skills` pack.*

### A. Upstream Contributions to `NVIDIA/skills`
- **[PR #1103](https://github.com/NVIDIA/skills/pull/1103) (Documentation & Quickstart):** Tested live with `skills` CLI `v1.10.1`, confirming that `npx skills@latest add nvidia/skills --agent gemini-cli --agent antigravity` detects Antigravity automatically and installs cleanly into `.agents/skills/<skill-name>/SKILL.md`. Added both clients to `README.md` and `docs/advanced-install.mdx` (including global discovery paths `~/.gemini/skills/` and `~/.gemini/config/skills/`).
- **[Feature Request / RFC #1104](https://github.com/NVIDIA/skills/issues/1104) (Plugin Pipeline):** Proposed adding **Google Antigravity (`plugin.json`)** and **Gemini CLI Extension (`gemini-extension.json`)** targets to `.github/scripts/build-plugins.py`, alongside the existing Claude Code, Codex, and Cursor manifests.

### B. Upstream Contribution to CNCF `kaito-project/kaito-cookbook`
- **[Issue #14](https://github.com/kaito-project/kaito-cookbook/issues/14) & [PR #15](https://github.com/kaito-project/kaito-cookbook/pull/15):** Contributed an end-to-end **AKS DCGM Observability, Grafana Dashboard & GPU FinOps** recipe for KAITO.
- Even better: real community peer review on Issue #14 sharpened the recipe further—catching the classic **vLLM VRAM preallocation gotcha** (why `vllm:kv_cache_usage_perc` beats raw `DCGM_FI_DEV_FB_USED` for healthy vLLM pods), separating **Loaded & Idle** GPUs from **Empty Idle** nodes, and switching to SKU-portable **`DCGM_FI_DEV_CLOCK_THROTTLE_REASONS`** bitmask alerting instead of a hard-coded temperature threshold.

### C. New Open-Source Repository: `ReiJr/azure-nvidia-ai-skills`
We packaged all of these production guardrails into a reusable, Apache 2.0 cross-agent repository: **[github.com/ReiJr/azure-nvidia-ai-skills](https://github.com/ReiJr/azure-nvidia-ai-skills)**.

---

## 2. Architecture: One Open-Source Repo, Six AI Coding Agents

Because the repository adheres to the open **[Agent Skills specification (`agentskills.io`)](https://agentskills.io/specification)** and ships native plugin manifests, a single codebase works seamlessly across **Google Antigravity, Gemini CLI, GitHub Copilot, Claude Code, Cursor, and Codex**:

![Cross-Agent Skills Architecture — One Open-Source Repo Powering Six AI Coding Agents](./assets/extra-01-agent-skills/diagram-01-cross-agent-skills-architecture.png)
*Figure 2 — Progressive disclosure and cross-agent delivery: agents load only lightweight YAML frontmatter at startup, activate full domain guardrails on demand, and can execute bundled FinOps scripts locally.*

### What's Inside `ReiJr/azure-nvidia-ai-skills`

| Skill / Manifest | Purpose | Production Guardrails Baked In |
| :--- | :--- | :--- |
| **`aks-nvidia-gpu-finops`** | AKS Managed GPU vs. KAITO vs. NVIDIA GPU Operator + FinOps | Mandatory `--gpu-driver none` for GPU Operator pools, MIG vs. Time-Slicing (`failRequestsGreaterThanOne: true`), `ama-metrics` DCGM keep-list, `vllm:kv_cache_usage_perc` vs. framebuffer VRAM, `DCGM_FI_DEV_CLOCK_THROTTLE_REASONS`, KAITO `ServiceMonitor` labeling, and bundled `gpu_finops_audit.py`. |
| **`foundry-nvidia-nim`** | NVIDIA NIM & Nemotron on Microsoft Foundry | Model routing matrix (Nemotron Ultra/Super vs. Nano vs. Parse NIM vs. Content Safety NIM), zero-hardcoded-secrets OpenAI SDK pattern, VNet/Private Link/Entra ID checklist, and TTFT/TPOT observability. |
| **`aks-agent-zero-trust`** | Zero-Trust Autonomous Agent Isolation | Privilege separation (GLAMR pattern), default-deny egress, secretless Gateway credential injection, **NVIDIA OpenShell (CNCF)** vs. **BYO-AKS Agent Sandbox (Kata microVMs)**, and structured-diff HITL approvals. |
| **Native Plugin Manifests** | Single-unit plugin installation | `plugin.json` + `assets/logo.svg` (Google Antigravity), `gemini-extension.json` (Gemini CLI), and `.claude-plugin/plugin.json` (Claude Code). |

---

## 3. Hands-On Demos: Using the Skills & Plugin in Practice

Let's walk through **three practical demos** you can run in under 2 minutes on your own machine—no live GPU cluster required to try them!

### Demo 1 — Live Discovery & Cross-Agent Installation (10 Seconds)

First, inspect what's inside the repository directly via Vercel's open `skills` CLI without even cloning it:

```bash
npx -y skills@latest add ReiJr/azure-nvidia-ai-skills --list
```

Now install all three skills for **Google Antigravity** and **Gemini CLI** (or swap in `--agent github-copilot`, `--agent claude-code`, `--agent cursor`, or `--agent codex`):

```bash
# Install for Google Antigravity and Gemini CLI (project scope -> .agents/skills/)
npx -y skills@latest add ReiJr/azure-nvidia-ai-skills \
  --agent antigravity \
  --agent gemini-cli \
  --yes

# Or install globally as a native Google Antigravity Plugin:
git clone https://github.com/ReiJr/azure-nvidia-ai-skills.git \
  ~/.gemini/config/plugins/azure-nvidia-ai-skills

# Or install as a Gemini CLI Extension:
gemini extensions install https://github.com/ReiJr/azure-nvidia-ai-skills
```

Want official NVIDIA product skills (like `cuopt`, `dynamo`, `nemo`, or `nvidia-skill-finder`) in Antigravity or Gemini CLI too? Thanks to the same standard verified in PR #1103:

```bash
npx -y skills@latest add nvidia/skills \
  --skill nvidia-skill-finder \
  --agent antigravity \
  --agent gemini-cli \
  --yes
```

---

### Demo 2 — Running the Bundled GPU FinOps Audit CLI (`aks-nvidia-gpu-finops`)

Watch the full end-to-end terminal flow: discovering the 3 skills, installing them into `.agents/skills/`, and executing the bundled zero-dependency `gpu_finops_audit.py` script in offline demo mode:

![Live Terminal Demo — Installing ReiJr/azure-nvidia-ai-skills and Running the Bundled GPU FinOps Audit CLI](./assets/extra-01-agent-skills/demo-01-install-and-audit-terminal.gif)
*Figure 3 — Live terminal demo: `npx skills` discovers all 3 skills automatically, installs them into `.agents/skills/`, and the bundled `gpu_finops_audit.py` classifies Empty Idle, Loaded & Idle, Low KV-Cache, and SRE Critical GPUs—surfacing 31.4% potential monthly savings.*

Try it yourself with Markdown table export (ideal for pasting into a PR, incident review, or executive FinOps report):

```bash
python3 .agents/skills/aks-nvidia-gpu-finops/scripts/gpu_finops_audit.py \
  --demo \
  --window 24h \
  --markdown
```

And against a real **Azure Monitor Managed Service for Prometheus** workspace:

```bash
python3 .agents/skills/aks-nvidia-gpu-finops/scripts/gpu_finops_audit.py \
  --prometheus-url "https://<your-workspace>.prometheus.monitor.azure.com" \
  --window 24h \
  --bearer-token "$AZURE_PROM_TOKEN" \
  --markdown
```

Notice the detail that makes this immediately useful for FinOps teams:
- It separates **`EMPTY IDLE NODE`** (compute `< 5%` and framebuffer `< 5%` -> reclaim the empty VM) from **`LOADED & IDLE`** (vLLM model preallocated 88% of VRAM, `0` active requests -> consolidate or scale-to-zero).
- It checks **`vllm:kv_cache_usage_perc`** rather than crying wolf on vLLM's normal 88% VRAM preallocation.
- It prints the **evaluated window (`24h`)** and **pricing reference** right in the header so engineers can cross-check estimates against the Azure bill.

---

### Demo 3 — Real Architecture Prompts in Antigravity, Gemini CLI, or GitHub Copilot

Once installed, you do not need to paste long system prompts or architecture checklists ever again. Just ask your agent naturally—progressive disclosure activates the exact `SKILL.md` automatically:

#### Prompt A — Activates `aks-nvidia-gpu-finops`
> *"I need to add a T4 dev node pool on AKS with 4x Time-Slicing via NVIDIA GPU Operator, plus a KAITO Workspace running Phi-4 Mini with vLLM prefix caching and Azure Managed Prometheus alerts that won't false-fire on vLLM VRAM preallocation."*

**What the skill ensures your agent gets right on the first try:**
- Generates `az aks nodepool add ... --gpu-driver none --node-taints sku=gpu:NoSchedule` (preventing the #1 AKS GPU Operator driver conflict).
- Adds `failRequestsGreaterThanOne: true` to the Time-Slicing `ConfigMap`.
- Uses the exact current KAITO preset ID `"microsoft/Phi-4-mini-instruct"` and reminds you to label the KAITO ClusterIP `Service` before applying a `ServiceMonitor`.
- Writes PromQL alerts using `vllm:kv_cache_usage_perc > 0.90`, separates loaded-but-idle vs. empty GPU nodes, and adds `DCGM_FI_DEV_CLOCK_THROTTLE_REASONS` to the `ama-metrics` keep-list.

#### Prompt B — Activates `foundry-nvidia-nim` + `aks-agent-zero-trust`
> *"Design a Zero-Trust coding agent on AKS that calls NVIDIA Nemotron on Microsoft Foundry. Keep secrets out of the sandbox container and require safe human approval before write actions."*

**What the skills ensure your agent produces:**
- Splits a lightweight **UX / Triage Agent** (**Nemotron-3 Nano**) from sandboxed **Execution Workers** (**Nemotron-3 Super**) following the GLAMR pattern.
- Enforces **default-deny egress** with explicit allowlists (Git host, corporate package registry, Private Link Foundry endpoint) and **secretless sandboxes** where the OpenShell Gateway injects credentials out-of-band.
- Compares **Microsoft Foundry Hosted Agents** vs. **BYO-AKS Agent Sandbox (Kata microVMs)** vs. **NVIDIA OpenShell (CNCF)**.
- Recommends structured before/after **diff previews** for HITL approvals (preventing approval fatigue) plus "stop-and-ask" trajectory evals.

---

## 4. What's Next & How You Can Join In

This is just **v0.1.0**, and the best part of building in the open is iterating with engineers solving real production challenges:

- **Try the pack & star/fork the repo:** [github.com/ReiJr/azure-nvidia-ai-skills](https://github.com/ReiJr/azure-nvidia-ai-skills)
- **Join the upstream discussions:**
  - Leave a thumbs-up or share your Gemini CLI / Antigravity plugin workflow on [NVIDIA/skills#1104](https://github.com/NVIDIA/skills/issues/1104)
  - Review or suggest improvements to our AKS FinOps recipe in [kaito-project/kaito-cookbook#15](https://github.com/kaito-project/kaito-cookbook/pull/15)
- **Upcoming skills on our roadmap:**
  - `foundry-iq-nemo-retriever` (Enterprise RAG with Foundry IQ + NVIDIA NeMo Retriever / Nemotron Parse NIM)
  - `azure-gpu-finops-mcp` (Turning our FinOps audit CLI into a live FastMCP server backed by the Azure Retail Prices API)

**Question for you:** Which Azure AI + NVIDIA workflow gives your team the biggest day-2 headache right now—and would you want to see it turned into an open Agent Skill next? Drop a comment below or open an issue on GitHub!

---

## Official References & Links

- **Open-Source Skill Pack (`ReiJr/azure-nvidia-ai-skills`):** [https://github.com/ReiJr/azure-nvidia-ai-skills](https://github.com/ReiJr/azure-nvidia-ai-skills)
- **NVIDIA Official Agent Skills & Plugins (`NVIDIA/skills`):** [https://github.com/NVIDIA/skills](https://github.com/NVIDIA/skills)
- **Upstream PR #1103 (Gemini CLI & Google Antigravity Docs):** [https://github.com/NVIDIA/skills/pull/1103](https://github.com/NVIDIA/skills/pull/1103)
- **Upstream RFC #1104 (Gemini CLI & Antigravity Plugin Targets):** [https://github.com/NVIDIA/skills/issues/1104](https://github.com/NVIDIA/skills/issues/1104)
- **Upstream PR #15 (CNCF KAITO Cookbook — AKS DCGM & FinOps Recipe):** [https://github.com/kaito-project/kaito-cookbook/pull/15](https://github.com/kaito-project/kaito-cookbook/pull/15)
- **Agent Skills Open Specification:** [https://agentskills.io/specification](https://agentskills.io/specification)
- **Microsoft Agent Skills Repositories:** [https://github.com/microsoft/skills](https://github.com/microsoft/skills) | [https://github.com/MicrosoftDocs/Agent-Skills](https://github.com/MicrosoftDocs/Agent-Skills)
- **Series Repository & Newsletter:** [https://github.com/ReiJr/blog-azure-nvidia-ia](https://github.com/ReiJr/blog-azure-nvidia-ia) | [https://azure-nvidia-ai.hashnode.dev/](https://azure-nvidia-ai.hashnode.dev/)
