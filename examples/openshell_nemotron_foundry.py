#!/usr/bin/env python3
"""Exemplo prático — Agente rodando dentro do NVIDIA OpenShell chamando Nemotron no Microsoft Foundry.

A ideia central de segurança:
- O código dentro do sandbox NÃO recebe nem lê chaves reais da API do Azure/Foundry.
- Ele aponta para o endpoint aprovado (roteado pelo OpenShell Gateway), que valida a política
  de egress (default-deny) e injeta o header Authorization fora do processo do agente.

Requisitos:
    pip install openai
"""

from __future__ import annotations

import os
from openai import OpenAI


def main() -> None:
    # Dentro do OpenShell Sandbox, o agente conversa via endpoint aprovado pelo Gateway.
    # O token real do Microsoft Foundry / NIM é injetado pelo OpenShell na saída autorizada.
    base_url = os.environ.get(
        "OPENSHELL_INFERENCE_URL",
        "https://<seu-nemotron-nim>.eastus2.inference.ml.azure.com/v1",
    )
    # Placeholder local — a credencial real nunca fica exposta dentro do container do agente
    api_key = os.environ.get("OPENSHELL_PLACEHOLDER_KEY", "openshell-managed-credential")
    model = os.environ.get("NEMOTRON_MODEL", "nvidia/nemotron-3-super")

    client = OpenAI(base_url=base_url, api_key=api_key)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é um agente SRE/AppSec operando dentro de um sandbox Zero-Trust "
                    "NVIDIA OpenShell. Analise riscos de egress e sugira correções objetivas."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Liste 3 controles práticos para impedir exfiltração de credenciais "
                    "quando um coding agent executa testes em um cluster AKS."
                ),
            },
        ],
        temperature=0.3,
        max_tokens=350,
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
