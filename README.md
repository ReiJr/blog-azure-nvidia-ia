# Blog Azure + NVIDIA AI (`blog-azure-nvidia-ia`)

Repositório central da série técnica focada em **Azure IA + NVIDIA IA** (separada da série anterior no LinkedIn), integrado ao blog no **Hashnode** (`https://azure-nvidia-ai.hashnode.dev/`) para versionamento em Markdown, backup automático e publicação sincronizada com a **LinkedIn Newsletter**.

## Fluxo Editorial (GitHub + Hashnode + LinkedIn Newsletter)

1. **Escrita / Rascunho:** produza o artigo em Markdown na pasta `posts/` (ou diretamente no editor do Hashnode).
2. **LinkedIn Newsletter:** publique a edição da série na LinkedIn Newsletter.
3. **Publicação no Hashnode (`https://azure-nvidia-ai.hashnode.dev/`):** publique o artigo completo via `scripts/publish_to_hashnode.py` (opcionalmente informando `--canonical-url` ou `canonical_url` no frontmatter apontando para a edição da Newsletter, ou mantendo o Hashnode como fonte técnica completa com código/arquitetura).
4. **Backup Automático:** o GitHub Actions sincroniza periodicamente o RSS do Hashnode para `posts/`, garantindo histórico versionado em Git.

## Estrutura do Projeto

```text
blog-azure-nvidia-ia/
├── .github/
│   └── workflows/
│       └── backup-hashnode.yml   # Sync automático do RSS do Hashnode -> posts/ (a cada 12h + manual)
├── posts/                        # Artigos em formato Markdown (.md)
├── scripts/
│   ├── publish_to_hashnode.py    # Publicação de artigos locais via API GraphQL do Hashnode
│   └── export_for_linkedin.py    # Converte o mesmo .md em HTML rico + PNG de tabelas para o LinkedIn Newsletter
├── .env.example                  # Modelo de variáveis de ambiente (não versionar .env)
├── .gitignore
├── requirements.txt
└── README.md
```

## Fluxo de Trabalho

### 1. Backup Automático (Hashnode -> GitHub)

O workflow [`.github/workflows/backup-hashnode.yml`](.github/workflows/backup-hashnode.yml) executa:
- **Agendado:** automaticamente a cada 12 horas (`0 */12 * * *`).
- **Manual:** sob demanda na aba **Actions** do GitHub (`workflow_dispatch`).

Ele lê o feed RSS `https://azure-nvidia-ai.hashnode.dev/rss.xml` usando Python (`feedparser` + `markdownify`), converte cada artigo para Markdown com metadados em frontmatter e faz commit automático de novos artigos ou atualizações dentro de `posts/`.

### 2. Publicação Direta (GitHub/Local -> Hashnode)

Para publicar um artigo escrito localmente em `posts/` diretamente no Hashnode:

1. **Instale as dependências Python** (opcional, recomendado):
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure o arquivo `.env`** na raiz do projeto (este arquivo é ignorado pelo Git):
   ```bash
   cp .env.example .env
   ```
   Preencha as variáveis:
   - `HASHNODE_TOKEN`: seu Personal Access Token (gerado em `https://hashnode.com/settings/developer`).
   - `HASHNODE_PUBLICATION_ID`: o ID da sua publicação no Hashnode.

3. **Crie seu artigo em Markdown** dentro de `posts/`, por exemplo `posts/aks-nvidia-gpu-operator.md`:
   ```markdown
   ---
   title: "Orquestrando GPUs NVIDIA no AKS com GPU Operator"
   subtitle: "Guia prático de AI Platform no Microsoft Azure"
   tags: ["Azure", "NVIDIA", "Kubernetes", "AI"]
   canonical_url: "https://www.linkedin.com/pulse/..." # opcional (se publicado antes na LinkedIn Newsletter)
   ---

   Conteúdo do artigo em Markdown...
   ```
   *(O frontmatter é opcional — se não for informado, o script extrai automaticamente o título do primeiro `# Título` do arquivo.)*

4. **Publique via script**:
   ```bash
   python scripts/publish_to_hashnode.py posts/aks-nvidia-gpu-operator.md
   ```
   Para enviar primeiro como **rascunho** no Hashnode ou informar a URL canônica via CLI:
   ```bash
   python scripts/publish_to_hashnode.py posts/aks-nvidia-gpu-operator.md --draft
   python scripts/publish_to_hashnode.py posts/aks-nvidia-gpu-operator.md --canonical-url "https://www.linkedin.com/pulse/..."
   ```
