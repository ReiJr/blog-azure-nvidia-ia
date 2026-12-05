#!/usr/bin/env python3
"""Exemplo 'Hello World' chamando um microserviço NVIDIA NIM no Azure AI Foundry.

Requisitos:
    pip install openai

Variáveis de ambiente esperadas:
    AZURE_NIM_ENDPOINT_URL="https://<seu-endpoint>.<regiao>.inference.ml.azure.com/v1"
    AZURE_NIM_API_KEY="<sua-chave-do-endpoint>"
    NIM_MODEL_NAME="nvidia/llama-3.1-nemotron-70b-instruct"  # ou o modelo deployado no Foundry
"""

from __future__ import annotations

import os
import time
from openai import OpenAI


def main() -> None:
    base_url = os.environ.get(
        "AZURE_NIM_ENDPOINT_URL",
        "https://<seu-endpoint>.eastus2.inference.ml.azure.com/v1",
    )
    api_key = os.environ.get("AZURE_NIM_API_KEY", "<sua-chave-do-endpoint>")
    model_name = os.environ.get(
        "NIM_MODEL_NAME",
        "nvidia/llama-3.1-nemotron-70b-instruct",
    )

    # Como o NVIDIA NIM expõe API compatível com OpenAI (/v1),
    # usamos diretamente o cliente padrão OpenAI apontando para o endpoint do Azure.
    client = OpenAI(base_url=base_url, api_key=api_key)

    prompt = "Resuma em 3 pontos por que usar NVIDIA NIM no Azure AI Foundry."
    print(f"[INFO] Endpoint : {base_url}")
    print(f"[INFO] Model    : {model_name}\n")
    print(f">>> Prompt: {prompt}\n")
    print("<<< Resposta (streaming):")

    start = time.perf_counter()
    first_token_time: float | None = None
    chunks = 0

    stream = client.chat.completions.create(
        model=model_name,
        messages=[
            {
                "role": "system",
                "content": "Você é um engenheiro especialista em AI Platform, Microsoft Azure e NVIDIA.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
        max_tokens=300,
        stream=True,
    )

    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            if first_token_time is None:
                first_token_time = time.perf_counter() - start
            chunks += 1
            print(delta, end="", flush=True)

    total_time = time.perf_counter() - start
    ttft_ms = (first_token_time or 0.0) * 1000
    print("\n\n" + "-" * 72)
    print(f"[OK] TTFT: {ttft_ms:.0f} ms | Tempo total: {total_time:.2f} s | Chunks: {chunks}")


if __name__ == "__main__":
    main()
