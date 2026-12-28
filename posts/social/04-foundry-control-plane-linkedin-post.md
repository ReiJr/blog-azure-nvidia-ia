# Post de Divulgação — LinkedIn (Edição #04 · Última Edição de 2026)

## Ordem das marcações (`@mentions`) no texto
1. `@Microsoft Azure`
2. `@Microsoft Brasil`
3. `@NVIDIA AI`

---

## Texto pronto para copiar e colar

Fechando 2026 com chave de ouro: saiu a última edição do ano da newsletter Azure & NVIDIA AI Engineering!

Se tem uma conversa que dominou a comunidade nos últimos meses, foi essa: o que realmente separa uma demo bonita de agente de IA de um sistema rodando de verdade em produção?

Para fechar o ano com mão na massa, peguei um projeto aberto real que coloquei no ar recentemente (o Portal Movimento Brasil Conhece) e documentei todo o processo de construir e colocar em produção um Control Plane Multi-Agente no Microsoft Foundry, dentro do @Microsoft Azure, gastando menos de R$ 15 por mês.

O foco aqui não foi só fazer o agente responder. Foi resolver a engenharia do Dia 2 que normalmente ninguém mostra:

1. Separação real de planos: deixei o portal público e o servidor MCP de leitura totalmente isolados de um Control Plane privado (Container Apps com ingress interno) que concentra as ações operacionais.
2. Zero API keys no código: toda a comunicação entre Foundry, Container Apps, ACR, Key Vault, App Configuration e Blob Storage usa Entra ID e Managed Identity com menor privilégio.
3. Human-in-the-Loop em código, nunca só no prompt: cada um dos 6 agentes tem escopo fechado de ferramentas, matriz de risco determinística (Tier 0, 1 e 2) e pausa obrigatória antes de qualquer mudança em produção, com plano de rollback e trilha de auditoria em SHA-256.
4. FinOps na prática: combinando gpt-4.1 no supervisor e gpt-4.1-mini nos especialistas, scale-to-zero e App Configuration Free, o custo real medido no Azure Budget neste mês ficou em R$ 8,16.

E como o objetivo da série é sempre mostrar a vida real sem filtro, também deixei no artigo 4 pegadinhas que encontrei durante o deploy (como um RequestConflict de paralelismo no Bicep, a mudança do SDK azure-ai-projects 2.x para create_version, um HTTP 403 que provou que o Zero-Trust funcionou e o tradeoff de cold start no scale-to-zero).

Essa série nasceu agora em dezembro junto com a comunidade da @Microsoft Brasil e de quem acompanha engenharia de plataforma, cloud e IA (incluindo o ecossistema @NVIDIA AI, que também usamos nas simulações em GPU L4 do projeto), e tem sido incrível trocar ideias com tanta gente boa por aqui.

Todo o código reproduzível, o Bicep e o blueprint de HITL estão abertos no GitHub para quem quiser testar ou adaptar.

Leia a Edição #04 completa no Hashnode:
https://azure-nvidia-ai.hashnode.dev/foundry-control-plane-multiagente-mcp-privado-hitl-finops

Acompanhe também pela Newsletter aqui no LinkedIn:
https://www.linkedin.com/newsletters/azure-nvidia-ai-engineering-7534813328578076672/

Blueprint e lab executável no GitHub:
https://github.com/ReiJr/blog-azure-nvidia-ia/tree/main/examples/foundry-control-plane-hitl

Projeto aberto em produção:
https://github.com/ReiJr/brasil-economia

Muito obrigado a todos que leram, comentaram, deram feedback e acompanharam o começo dessa jornada em 2026. Desejo boas festas para vocês e suas famílias, um ótimo descanso, e até 2027 com muito mais conteúdo prático, labs reais e código aberto!

#AzureAI #MicrosoftFoundry #MCP #AIAgents #FinOps #PlatformEngineering #DevOps #SRE #ZeroTrust #OpenSource
