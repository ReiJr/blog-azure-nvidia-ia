# LinkedIn Newsletter Launch Post — Special Edition (English)

> **Dica ao colar no LinkedIn:** substitua `@NVIDIA`, `@NVIDIA AI`, `@Microsoft` e `@Microsoft Azure` digitando `@` e selecionando as páginas oficiais no menu suspenso do LinkedIn para ativar as marcações azuis.

---

## Option 1 — Complete & Storytelling (Recommended)

This week I am sharing a Special Edition of the newsletter in English, focused on something I spent the last few days building in public for the @Microsoft, @Microsoft Azure, @NVIDIA, and @NVIDIA AI communities.

While digging into NVIDIA's official Agent Skills catalog (`NVIDIA/skills`) alongside Microsoft's Agent Skills repos, two practical gaps stood out:
1. `NVIDIA/skills` had great Quickstart guides for Claude Code, Codex, and Cursor, but nothing documented yet for Gemini CLI or Google Antigravity (even though both already discover `.agents/skills/` natively).
2. There was no open-source skill pack focused specifically on the real production intersection of Microsoft Azure AI + NVIDIA GPU engineering.

So I decided to build and contribute upstream:
- Opened PR #1103 and RFC #1104 on `NVIDIA/skills` to add Gemini CLI and Google Antigravity docs (tested live with `skills v1.10.1`) and propose native plugin targets.
- Contributed PR #15 to the CNCF `kaito-project/kaito-cookbook` with an end-to-end AKS DCGM + Azure Managed Prometheus + Grafana + vLLM KV-Cache FinOps recipe (hardened with great community feedback on Issue #14!).
- Published `ReiJr/azure-nvidia-ai-skills` (Apache 2.0), a cross-agent skill pack & plugin compatible with Google Antigravity, Gemini CLI, GitHub Copilot, Claude Code, Cursor, and Codex.

Inside this Special Edition, I walk through the full architecture plus 3 hands-on demos you can try in under 2 minutes with a single command:
`npx -y skills@latest add ReiJr/azure-nvidia-ai-skills`

Would love to hear from engineers working with AKS, Microsoft Foundry, KAITO, or NVIDIA NIM: which Azure + NVIDIA day-2 workflow would you like to see turned into an open Agent Skill next?

Repo: https://github.com/ReiJr/azure-nvidia-ai-skills

#Microsoft #MicrosoftAzure #NVIDIA #NVIDIAAI #AgentSkills #AKS #KAITO #FinOps #MLOps #OpenSource #GeminiCLI #Antigravity

---

## Option 2 — Shorter & Punchier (Ideal for the Newsletter Publish Box)

Sharing a Special Edition in English today!

Over the last few days I built and contributed a set of open Agent Skills connecting @Microsoft, @Microsoft Azure, @NVIDIA, and @NVIDIA AI workflows across Google Antigravity, Gemini CLI, GitHub Copilot, Claude Code, Cursor, and Codex:

- PR #1103 & RFC #1104 on `NVIDIA/skills` bringing Gemini CLI and Google Antigravity support to the catalog
- PR #15 on CNCF `kaito-project/kaito-cookbook` for AKS GPU observability (DCGM + vLLM KV-Cache + Grafana + FinOps)
- New open-source repo `ReiJr/azure-nvidia-ai-skills` with 3 production skills (`aks-nvidia-gpu-finops`, `foundry-nvidia-nim`, `aks-agent-zero-trust`) and a bundled GPU FinOps audit CLI

In this edition you will find 3 quick hands-on demos you can test locally right away:
`npx -y skills@latest add ReiJr/azure-nvidia-ai-skills`

Check out the full edition and let me know what Azure + NVIDIA skill we should add next!

GitHub: https://github.com/ReiJr/azure-nvidia-ai-skills

#Microsoft #AzureAI #NVIDIA #NVIDIAAI #AgentSkills #Kubernetes #AKS #FinOps #OpenSource
