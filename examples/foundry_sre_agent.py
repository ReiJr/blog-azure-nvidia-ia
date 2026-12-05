#!/usr/bin/env python3
"""Exemplo prático — Invocando um Agente no Microsoft Foundry Agent Service com Entra ID.

Requisitos:
    pip install azure-ai-projects azure-identity openai

Variáveis de ambiente esperadas:
    AZURE_FOUNDRY_PROJECT_ENDPOINT="https://<seu-recurso>.services.ai.azure.com/api/projects/<seu-projeto>"
    FOUNDRY_MODEL_DEPLOYMENT="gpt-4o"  # ou qualquer modelo do Foundry Model Catalog
"""

from __future__ import annotations

import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential


def main() -> None:
    project_endpoint = os.environ.get(
        "AZURE_FOUNDRY_PROJECT_ENDPOINT",
        "https://<seu-recurso>.services.ai.azure.com/api/projects/<seu-projeto>",
    )
    model_deployment = os.environ.get("FOUNDRY_MODEL_DEPLOYMENT", "gpt-4o")

    # Autenticação corporativa sem chaves estáticas (Microsoft Entra ID / Managed Identity)
    project_client = AIProjectClient(
        endpoint=project_endpoint,
        credential=DefaultAzureCredential(),
    )

    # Cliente compatível com a Responses API do Microsoft Foundry
    openai_client = project_client.get_openai_client()

    prompt = (
        "Avalie um cluster AKS com node pool NC-series rodando a 24% de uso fora "
        "do horário comercial e sugira 3 ações práticas de FinOps e resiliência."
    )

    print(f"[INFO] Project : {project_endpoint}")
    print(f"[INFO] Model   : {model_deployment}")
    print(f"[INFO] Auth    : DefaultAzureCredential (Microsoft Entra ID)\n")
    print(f">>> Prompt: {prompt}\n")
    print("<<< Resposta do Agente:")

    response = openai_client.responses.create(
        model=model_deployment,
        instructions=(
            "Você é um arquiteto especialista em Microsoft Foundry, AKS, "
            "FinOps e SRE. Responda de forma objetiva e acionável."
        ),
        input=prompt,
    )

    print(response.output_text)


if __name__ == "__main__":
    main()
