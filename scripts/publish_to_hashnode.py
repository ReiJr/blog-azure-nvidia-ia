#!/usr/bin/env python3
"""Publica um artigo Markdown da pasta posts/ diretamente no Hashnode via API GraphQL."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HASHNODE_GQL_ENDPOINT = "https://gql.hashnode.com"

PUBLISH_POST_MUTATION = """
mutation PublishPost($input: PublishPostInput!) {
  publishPost(input: $input) {
    post {
      id
      title
      slug
      url
      publishedAt
    }
  }
}
"""

CREATE_DRAFT_MUTATION = """
mutation CreateDraft($input: CreateDraftInput!) {
  createDraft(input: $input) {
    draft {
      id
      title
      slug
    }
  }
}
"""


def load_env_file(env_path: Path) -> None:
    """Carrega variáveis do arquivo .env usando python-dotenv ou parser nativo."""
    if not env_path.exists():
        return

    try:
        from dotenv import load_dotenv  # type: ignore

        load_dotenv(dotenv_path=env_path)
        return
    except ImportError:
        pass

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Extrai frontmatter YAML simples (se presente) e retorna (metadata, body)."""
    match = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?(.*)$", text, flags=re.DOTALL)
    if not match:
        return {}, text

    raw_meta, body = match.group(1), match.group(2)
    metadata: dict[str, Any] = {}

    for line in raw_meta.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, raw_val = line.split(":", 1)
        key = key.strip().lower()
        val = raw_val.strip()

        if val.startswith("[") and val.endswith("]"):
            items = [
                item.strip().strip('"').strip("'")
                for item in val[1:-1].split(",")
                if item.strip()
            ]
            metadata[key] = items
        else:
            metadata[key] = val.strip('"').strip("'")

    return metadata, body


def extract_title_and_body(markdown_text: str, fallback_title: str) -> tuple[str, str, dict[str, Any]]:
    """Extrai título, corpo Markdown e metadados opcionais do arquivo .md."""
    metadata, body = parse_frontmatter(markdown_text)
    body = body.lstrip("\r\n")

    title = str(metadata.get("title") or "").strip()
    lines = body.splitlines()

    # Procura o primeiro heading H1 (# Título)
    h1_index = None
    h1_title = ""
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("# "):
            h1_index = idx
            h1_title = stripped[2:].strip()
        break

    if not title and h1_title:
        title = h1_title

    # Remove o H1 inicial do corpo para evitar título duplicado no Hashnode
    if h1_index is not None and (not metadata.get("title") or h1_title.lower() == title.lower()):
        remaining = lines[:h1_index] + lines[h1_index + 1 :]
        body = "\n".join(remaining).lstrip("\r\n")

    if not title:
        title = fallback_title.replace("-", " ").replace("_", " ").strip().title()

    return title, body.strip(), metadata


def send_graphql_request(token: str, query: str, variables: dict[str, Any]) -> dict[str, Any]:
    """Envia requisição GraphQL para a API do Hashnode."""
    payload = {"query": query, "variables": variables}
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": token,
    }

    try:
        import requests  # type: ignore

        response = requests.post(
            HASHNODE_GQL_ENDPOINT,
            json=payload,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "")
        if "application/json" not in content_type.lower():
            raise RuntimeError(
                f"Resposta inesperada (não-JSON) da API do Hashnode "
                f"(URL final: {response.url}, Content-Type: {content_type}). "
                f"Verifique se o blog possui acesso à GraphQL API (Hashnode Pro) e se o token é válido."
            )
        return response.json()
    except ImportError:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            HASHNODE_GQL_ENDPOINT,
            data=data,
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" not in content_type.lower():
                    raise RuntimeError(
                        f"Resposta inesperada (não-JSON) da API do Hashnode "
                        f"(URL final: {resp.geturl()}, Content-Type: {content_type}). "
                        f"Verifique se o blog possui acesso à GraphQL API (Hashnode Pro) e se o token é válido."
                    )
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Erro HTTP {exc.code}: {error_body}") from exc


def resolve_markdown_path(input_arg: str, project_root: Path) -> Path:
    """Resolve o caminho do arquivo .md (aceita caminho direto ou relativo a posts/)."""
    candidate = Path(input_arg)
    if candidate.is_file():
        return candidate.resolve()

    in_posts = project_root / "posts" / input_arg
    if in_posts.is_file():
        return in_posts.resolve()

    if not input_arg.endswith(".md"):
        with_ext = project_root / "posts" / f"{input_arg}.md"
        if with_ext.is_file():
            return with_ext.resolve()

    raise FileNotFoundError(f"Arquivo Markdown não encontrado: {input_arg}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Publica um artigo Markdown de posts/ no Hashnode via GraphQL API."
    )
    parser.add_argument(
        "file",
        help="Caminho do arquivo .md (ex: posts/meu-artigo.md ou meu-artigo.md)",
    )
    parser.add_argument(
        "--title",
        help="Sobrescreve o título extraído do arquivo Markdown.",
    )
    parser.add_argument(
        "--subtitle",
        help="Subtítulo opcional do artigo.",
    )
    parser.add_argument(
        "--slug",
        help="Slug customizado opcional.",
    )
    parser.add_argument(
        "--canonical-url",
        help="URL canônica opcional (ex.: link da edição na LinkedIn Newsletter).",
    )
    parser.add_argument(
        "--draft",
        action="store_true",
        help="Salva como rascunho (createDraft) em vez de publicar imediatamente.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    load_env_file(project_root / ".env")

    token = os.getenv("HASHNODE_TOKEN", "").strip()
    publication_id = os.getenv("HASHNODE_PUBLICATION_ID", "").strip()

    if not token or not publication_id:
        print(
            "Erro: defina HASHNODE_TOKEN e HASHNODE_PUBLICATION_ID no arquivo .env "
            "(veja .env.example).",
            file=sys.stderr,
        )
        return 1

    try:
        md_path = resolve_markdown_path(args.file, project_root)
    except FileNotFoundError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    raw_text = md_path.read_text(encoding="utf-8")
    extracted_title, body, metadata = extract_title_and_body(raw_text, md_path.stem)

    title = args.title or extracted_title
    subtitle = args.subtitle or metadata.get("subtitle")
    slug = args.slug or metadata.get("slug")
    canonical_url = (
        args.canonical_url
        or metadata.get("canonical_url")
        or metadata.get("original_article_url")
    )

    if not body:
        print("Erro: o corpo do artigo está vazio.", file=sys.stderr)
        return 1

    post_input: dict[str, Any] = {
        "publicationId": publication_id,
        "title": title,
        "contentMarkdown": body,
    }
    if subtitle:
        post_input["subtitle"] = str(subtitle)
    if slug:
        post_input["slug"] = str(slug)
    if canonical_url:
        post_input["originalArticleURL"] = str(canonical_url)

    tags = metadata.get("tags")
    if isinstance(tags, list) and tags:
        post_input["tags"] = [
            {"slug": re.sub(r"[^a-z0-9-]+", "-", t.lower()).strip("-"), "name": t}
            for t in tags
            if t
        ]

    mutation = CREATE_DRAFT_MUTATION if args.draft else PUBLISH_POST_MUTATION
    action_label = "rascunho criado" if args.draft else "artigo publicado"

    try:
        result = send_graphql_request(token, mutation, {"input": post_input})
    except Exception as exc:
        print(f"Erro ao comunicar com a API do Hashnode: {exc}", file=sys.stderr)
        return 1

    if result.get("errors"):
        print("A API do Hashnode retornou erros:", file=sys.stderr)
        print(json.dumps(result["errors"], indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    if args.draft:
        draft = result.get("data", {}).get("createDraft", {}).get("draft", {})
        print(f"Sucesso ({action_label})!")
        print(f"  ID:    {draft.get('id')}")
        print(f"  Title: {draft.get('title')}")
        print(f"  Slug:  {draft.get('slug')}")
    else:
        post = result.get("data", {}).get("publishPost", {}).get("post", {})
        print(f"Sucesso ({action_label})!")
        print(f"  ID:    {post.get('id')}")
        print(f"  Title: {post.get('title')}")
        print(f"  Slug:  {post.get('slug')}")
        print(f"  URL:   {post.get('url')}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
