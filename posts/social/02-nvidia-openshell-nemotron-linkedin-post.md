# Post de Publicação da Newsletter — Edição #02

> **Onde usar:** cole diretamente no campo *"Tell your network what this edition of your newsletter is about..."* ao publicar a Edição #02 na LinkedIn Newsletter. Ao colar, apague a última letra de cada `@menção` e selecione o perfil/página no dropdown do LinkedIn para enviar a notificação real.

---

Passei a semana inteira estudando a fundo segurança para agentes autônomos para trazer a edição #02 da newsletter Azure & NVIDIA AI Engineering — e o gatilho definitivo foi acompanhar o excelente evento "How to Secure AI Agents with OpenShell | Nemotron Labs", da @NVIDIA e @NVIDIA AI! 🚀

Quero agradecer e destacar o nível técnico absurdo da discussão conduzida por @Chris Alexiuk junto ao time de engenharia e pesquisa da @NVIDIA:
• @Johnny Greco (Head of OpenShell Research)
• @Ryan Angilly (Distinguished Engineer, Agent Systems Research)
• @Vishwanath Raman (Director, AI Products)
• @Sean Lopp (Sr Technical Marketing Engineer)

Quem quiser conferir o replay da live, vale cada minuto:
🎥 https://www.linkedin.com/events/7535513012367974400/

Quando um agente autônomo passa a rodar por horas escrevendo código, executando ferramentas e chamando APIs, confiar apenas em "system prompt" não segura a operação. A segurança precisa sair do modelo e ir para o ambiente de execução.

Nesta edição #02, conectei tudo o que estudei do ecossistema OpenShell + Nemotron diretamente ao Microsoft Foundry no Azure:
🔹 NVIDIA OpenShell (CNCF) & OpenShell-Research: isolamento Zero-Trust no kernel, egress default-deny, injeção de credenciais fora do sandbox (o agente nunca vê tokens reais!) e verificação formal de políticas com o Policy Prover.
🔹 Padrão Kubernetes (GLAMR + OpenShell) e NVIDIA Sentry: Sandbox CRD no K8s para coding/SRE agents e defesa em profundidade no silício com DPUs BlueField-4 e contenção em milissegundos.
🔹 Família NVIDIA Nemotron no Microsoft Foundry: quando usar Nemotron-3 Ultra/Super, Nemotron-3 Nano, Nemotron Parse NIM e Content Safety NIM conectados como Inference Hub autorizado pelo OpenShell Gateway.
🔹 3 usos práticos imediatos + exemplo Python sem credenciais expostas, diagramas e GIF prático.

Código, diagramas e referências oficiais abertos no GitHub:
👉 https://github.com/ReiJr/blog-azure-nvidia-ia

Me conta nos comentários: no seu time, como vocês isolam credenciais e controlam egress quando um agente executa código ou ferramentas em produção? 👇

#NVIDIA #NVIDIAAI #OpenShell #Nemotron #AzureAI #MicrosoftFoundry #AgentSecurity #ZeroTrust #Kubernetes #AKS #AIPlatform #SRE #DevOps
