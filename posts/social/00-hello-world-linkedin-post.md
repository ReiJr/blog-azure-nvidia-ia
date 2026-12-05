# Post de Divulgação no LinkedIn — Edição #00 ("Hello, World!")

> **Mídia sugerida para anexar ao post:** `posts/assets/00-hello-world/demo-nim-azure-foundry.gif` *(ou a capa `cover-hello-world-azure-nvidia.jpg`)*

---

Estou lançando uma **nova série técnica** dedicada a quem constrói e opera **Plataformas de IA em produção**: **Azure & NVIDIA AI Engineering**. 🚀

Depois de acompanhar de perto os desafios reais de levar IA para além de protótipos, ficou claro que o gargalo quase nunca é "qual prompt escrever" — mas sim **arquitetura, latência de GPU, governança de dados, FinOps e operação estilo SRE/DevOps**.

Um detalhe importante sobre a série: **nem todo artigo vai misturar Azure e NVIDIA ao mesmo tempo**. Em algumas edições, vamos mergulhar 100% em serviços **Microsoft Azure AI**; em outras, 100% no ecossistema **NVIDIA AI**; e, quando fizer sentido em produção, conectamos as duas pontas.

E para abrir a série no melhor estilo **"Hello, World!"**, começamos por um dos encontros mais práticos desse ecossistema hoje: **NVIDIA NIM rodando no Microsoft Azure AI Foundry**.

No artigo de estreia você vai encontrar:
- 🧱 **Arquitetura em 4 camadas:** como o Azure AI Foundry (Control Plane, Entra ID, Private Link, Monitoramento) se conecta aos containers NVIDIA NIM (TensorRT-LLM / vLLM / API OpenAI-compatible `/v1`).
- ⚖️ **Comparativo prático de deploy & FinOps:** quando escolher *Managed Online Endpoints*, *AKS + NVIDIA GPU Operator* ou *Azure Container Apps (Serverless GPUs)*.
- 💻 **Exemplo prático em Python + `curl`:** chamando um NIM no Azure AI Foundry com o SDK padrão `openai` em streaming + medição de TTFT (sem prender seu código a um único provedor).

📌 **Onde acompanhar:**
- **LinkedIn Newsletter (Azure & NVIDIA AI Engineering):** https://www.linkedin.com/newsletters/7534813328578076672/
- **Blog técnico completo (Hashnode):** https://azure-nvidia-ai.hashnode.dev/
- **Código, diagramas e templates abertos (GitHub):** https://github.com/ReiJr/blog-azure-nvidia-ia

👇 Me conta nos comentários: hoje, qual é o seu maior desafio ao levar IA para produção — **custo de GPU, latência, segurança/governança ou operação em escala**? E qual tema você quer ver na próxima edição?

#AzureAI #NVIDIA #NVIDIANIM #AzureAIFoundry #AIPlatform #MLOps #SRE #DevOps #Kubernetes #CloudArchitecture
