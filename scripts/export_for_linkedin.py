#!/usr/bin/env python3
"""Converte um artigo Markdown de posts/ em HTML rico pronto para colar no LinkedIn Newsletter.

Recursos:
- Usa o mesmo arquivo .md do GitHub/Hashnode como fonte única da verdade (evita perder itens).
- Renderiza tabelas Markdown em imagens PNG dark-mode (pois o editor do LinkedIn não suporta <table>).
- Gera HTML semântico limpo (<h2>, <h3>, <p>, <strong>, <em>, <ul>, <ol>, <blockquote>, <pre><code>, <a>, <hr>)
  sem linhas em branco duplicadas, preservando negrito, listas, blocos de código, links e legendas de imagem.
- Opcionalmente exibe o manifesto das imagens + legendas na ordem exata de inserção.

Uso:
    py scripts/export_for_linkedin.py posts/00-hello-world-azure-ai-nvidia-nim.md
"""

from __future__ import annotations

import argparse
import html
import re
import textwrap
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in candidates:
        p = Path(r"C:\Windows\Fonts") / name
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def strip_md_inline(text: str) -> str:
    """Remove sintaxe Markdown inline para renderização em PNG de tabela."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text.strip()


def render_markdown_table_to_png(
    headers: list[str],
    rows: list[list[str]],
    out_path: Path,
    title: str = "Comparativo Técnico",
) -> Path:
    """Renderiza uma tabela Markdown em PNG dark-mode no padrão Azure + NVIDIA."""
    font_title = load_font(["segoeuib.ttf", "arialbd.ttf"], 24)
    font_head = load_font(["segoeuib.ttf", "arialbd.ttf"], 17)
    font_cell_bold = load_font(["segoeuib.ttf", "arialbd.ttf"], 15)
    font_cell = load_font(["segoeui.ttf", "arial.ttf"], 15)
    font_footer = load_font(["consola.ttf", "cour.ttf"], 14)

    W = 1600
    pad_x = 48
    inner_w = W - 2 * pad_x
    ncols = len(headers)

    # Pesos de largura inteligentes respeitando o tamanho mínimo do cabeçalho de cada coluna
    avg_lens = []
    for c in range(ncols):
        head_len = len(strip_md_inline(headers[c]))
        col_texts = [strip_md_inline(headers[c])] + [
            strip_md_inline(r[c]) if c < len(r) else "" for r in rows
        ]
        avg_val = sum(len(t) for t in col_texts) / max(1, len(col_texts))
        min_w = 34 if c == 0 else 22
        avg_lens.append(max(min_w, head_len * 1.6, avg_val))
    total_weight = sum(avg_lens)
    col_widths = [int(inner_w * (w / total_weight)) for w in avg_lens]
    col_widths[-1] += inner_w - sum(col_widths)

    # Quebra de texto por célula
    wrapped_rows: list[list[list[str]]] = []
    row_heights: list[int] = []
    for row in rows:
        wrow: list[list[str]] = []
        max_lines = 1
        for c in range(ncols):
            raw = strip_md_inline(row[c]) if c < len(row) else ""
            chars_per_line = max(14, int((col_widths[c] - 32) / 8.2))
            lines = textwrap.wrap(raw, width=chars_per_line) or [""]
            wrow.append(lines)
            max_lines = max(max_lines, len(lines))
        wrapped_rows.append(wrow)
        row_heights.append(max(62, max_lines * 24 + 28))

    header_banner_h = 84
    table_head_h = 56
    footer_h = 46
    H = 28 + header_banner_h + 20 + table_head_h + sum(row_heights) + footer_h + 16

    img = Image.new("RGB", (W, H), "#0B1120")
    draw = ImageDraw.Draw(img)

    # Grade sutil
    for gx in range(0, W, 40):
        draw.line([(gx, 0), (gx, H)], fill="#111A2E", width=1)
    for gy in range(0, H, 40):
        draw.line([(0, gy), (W, gy)], fill="#111A2E", width=1)

    # Banner superior
    draw.rounded_rectangle(
        (pad_x, 28, W - pad_x, 28 + header_banner_h),
        radius=14,
        fill="#0F172A",
        outline="#1E293B",
        width=2,
    )
    draw.text((pad_x + 26, 48), title, font=font_title, fill="#F8FAFC")

    # Container da tabela
    ty = 28 + header_banner_h + 20
    table_bottom = ty + table_head_h + sum(row_heights)
    draw.rounded_rectangle(
        (pad_x, ty, W - pad_x, table_bottom),
        radius=14,
        fill="#0D1526",
        outline="#0078D4",
        width=2,
    )

    # Cabeçalho da tabela
    draw.rounded_rectangle(
        (pad_x, ty, W - pad_x, ty + table_head_h),
        radius=14,
        fill="#0D2240",
    )
    draw.rectangle((pad_x, ty + table_head_h - 14, W - pad_x, ty + table_head_h), fill="#0D2240")
    draw.line([(pad_x, ty + table_head_h), (W - pad_x, ty + table_head_h)], fill="#0078D4", width=2)

    cx = pad_x
    for c, htext in enumerate(headers):
        draw.text((cx + 18, ty + 16), strip_md_inline(htext), font=font_head, fill="#60A5FA")
        if c > 0:
            draw.line([(cx, ty), (cx, table_bottom)], fill="#1E293B", width=1)
        cx += col_widths[c]

    # Linhas de dados
    cy = ty + table_head_h
    for r_idx, (wrow, rh) in enumerate(zip(wrapped_rows, row_heights)):
        if r_idx % 2 == 1:
            draw.rectangle((pad_x + 2, cy, W - pad_x - 2, cy + rh), fill="#111C33")
        if r_idx > 0:
            draw.line([(pad_x, cy), (W - pad_x, cy)], fill="#1E293B", width=1)

        cx = pad_x
        for c, lines in enumerate(wrow):
            use_font = font_cell_bold if c == 0 else font_cell
            use_color = "#A3E635" if c == 0 else "#E2E8F0"
            ly = cy + 14
            for line in lines:
                draw.text((cx + 18, ly), line, font=use_font, fill=use_color)
                ly += 24
            if c > 0:
                draw.line([(cx, cy), (cx, cy + rh)], fill="#1E293B", width=1)
            cx += col_widths[c]
        cy += rh

    # Redesenha borda externa limpa
    draw.rounded_rectangle(
        (pad_x, ty, W - pad_x, table_bottom),
        radius=14,
        outline="#0078D4",
        width=2,
    )

    draw.text(
        (pad_x + 6, table_bottom + 18),
        "Azure & NVIDIA AI Engineering  |  azure-nvidia-ai.hashnode.dev  |  github.com/ReiJr/blog-azure-nvidia-ia",
        font=font_footer,
        fill="#64748B",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)
    return out_path


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?(.*)$", text, flags=re.DOTALL)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return meta, match.group(2)


def format_inline_html(text: str) -> str:
    """Converte formatação inline Markdown para HTML limpo aceito pelo LinkedIn."""
    # Protege inline code e links Markdown primeiro (evita <a> aninhado)
    tokens: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00TOK{len(tokens) - 1}\x00"

    def _stash_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1))
        url = html.escape(m.group(2), quote=True)
        tokens.append(f'<a href="{url}">{label}</a>')
        return f"\x00TOK{len(tokens) - 1}\x00"

    text = re.sub(r"`([^`]+)`", _stash_code, text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", _stash_link, text)
    text = html.escape(text)

    # Autolinks bare https://...
    text = re.sub(
        r"(https?://[^\s<)]+)",
        r'<a href="\1">\1</a>',
        text,
    )
    # Negrito e itálico
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)

    for idx, token in enumerate(tokens):
        text = text.replace(f"\x00TOK{idx}\x00", token)
    return text


def is_table_separator(line: str) -> bool:
    stripped = line.strip()
    return bool(re.match(r"^\|?[\s:\-|]+\|?$", stripped)) and "-" in stripped and "|" in stripped


def split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def convert_markdown_to_linkedin_html(
    md_path: Path,
    assets_dir: Path,
    table_title: str = "Comparativo Técnico",
) -> tuple[str, list[dict[str, str]]]:
    raw = md_path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    lines = body.splitlines()

    html_parts: list[str] = []
    media_manifest: list[dict[str, str]] = []
    table_counter = 0
    first_image_is_cover = True

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Ignora H1 inicial (vai no campo Título do LinkedIn)
        if stripped.startswith("# ") and not html_parts:
            i += 1
            continue

        # Imagem Markdown ![alt](src) seguida opcionalmente de legenda em itálico (*Figura ...*)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_match:
            alt_text, src = img_match.group(1).strip(), img_match.group(2).strip()
            caption = alt_text
            # Checa se a próxima linha não-vazia é uma legenda em itálico (*...*)
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                cap_match = re.match(r"^\*(.+)\*$", lines[j].strip())
                if cap_match:
                    caption = cap_match.group(1).strip()
                    i = j

            img_name = Path(src).name
            if first_image_is_cover and "cover" in img_name.lower():
                first_image_is_cover = False
                media_manifest.append(
                    {"role": "cover", "file": img_name, "caption": caption}
                )
            else:
                first_image_is_cover = False
                marker = f"[[MEDIA:{img_name}]]"
                media_manifest.append(
                    {"role": "inline", "file": img_name, "caption": caption, "marker": marker}
                )
                html_parts.append(f"<p>{html.escape(marker)}</p>")
            i += 1
            continue

        # Separador horizontal
        if stripped in ("---", "***", "___"):
            html_parts.append("<hr>")
            i += 1
            continue

        # Headings
        if stripped.startswith("## "):
            html_parts.append(f"<h2>{format_inline_html(stripped[3:].strip())}</h2>")
            i += 1
            continue
        if stripped.startswith("### "):
            html_parts.append(f"<h3>{format_inline_html(stripped[4:].strip())}</h3>")
            i += 1
            continue

        # Bloco de código cercado
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # pula ``` de fechamento
            code_escaped = html.escape("\n".join(code_lines))
            html_parts.append(f"<pre><code>{code_escaped}</code></pre>")
            continue

        # Tabela Markdown -> renderiza para PNG e insere marcador de mídia!
        if "|" in stripped and i + 1 < n and is_table_separator(lines[i + 1]):
            headers = split_table_row(stripped)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(split_table_row(lines[i]))
                i += 1
            table_counter += 1
            table_filename = f"table-{table_counter:02d}-comparativo.png"
            table_png = assets_dir / table_filename
            render_markdown_table_to_png(
                headers=headers,
                rows=rows,
                out_path=table_png,
                title=table_title,
            )
            caption = f"Tabela {table_counter} — {table_title}."
            marker = f"[[MEDIA:{table_filename}]]"
            media_manifest.append(
                {"role": "inline_table", "file": table_filename, "caption": caption, "marker": marker}
            )
            html_parts.append(f"<p>{html.escape(marker)}</p>")
            continue

        # Blockquote
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                qtext = lines[i].strip().lstrip(">").strip()
                if qtext:
                    quote_lines.append(format_inline_html(qtext))
                i += 1
            html_parts.append(f"<blockquote><p>{'<br>'.join(quote_lines)}</p></blockquote>")
            continue

        # Lista não-ordenada
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                item_text = re.sub(r"^[-*]\s+", "", lines[i].strip())
                items.append(f"<li>{format_inline_html(item_text)}</li>")
                i += 1
            html_parts.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Lista ordenada
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{format_inline_html(item_text)}</li>")
                i += 1
            html_parts.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Parágrafo normal (agrupa linhas contínuas do mesmo parágrafo)
        para_lines = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "```", "---", "!["))
            and not re.match(r"^([-*]|\d+\.)\s+", lines[i].strip())
        ):
            para_lines.append(lines[i].strip())
            i += 1
        html_parts.append(f"<p>{format_inline_html(' '.join(para_lines))}</p>")

    return "\n".join(html_parts), media_manifest


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Exporta um artigo Markdown de posts/ para HTML rico pronto para o LinkedIn Newsletter."
    )
    parser.add_argument("file", help="Caminho do arquivo .md em posts/")
    parser.add_argument("--assets-dir", help="Pasta de assets do artigo (opcional)")
    parser.add_argument("--output-html", help="Caminho de saída do HTML rico (opcional)")
    parser.add_argument("--table-title", default="Comparativo Técnico", help="Título da tabela PNG (opcional)")
    args = parser.parse_args()

    md_path = Path(args.file).resolve()
    if not md_path.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {md_path}")

    slug_dir = md_path.stem.split("-")[0] + "-hello-world" if md_path.stem.startswith("00-") else md_path.stem
    assets_dir = Path(args.assets_dir).resolve() if args.assets_dir else md_path.parent / "assets" / slug_dir
    out_html = Path(args.output_html).resolve() if args.output_html else md_path.parent / "linkedin" / f"{md_path.stem}.html"
    out_html.parent.mkdir(parents=True, exist_ok=True)

    fragment, manifest = convert_markdown_to_linkedin_html(md_path, assets_dir, table_title=args.table_title)

    full_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>{html.escape(md_path.stem)} — LinkedIn Rich Copy</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 760px; margin: 40px auto; line-height: 1.6; color: #111; padding: 0 20px; }}
    pre {{ background: #f4f6f8; padding: 14px; border-radius: 8px; overflow-x: auto; }}
    blockquote {{ border-left: 4px solid #0078D4; margin: 16px 0; padding: 8px 16px; background: #f8fafc; }}
  </style>
</head>
<body>
{fragment}
</body>
</html>
"""
    out_html.write_text(full_html, encoding="utf-8")

    # Também salva o fragmento puro para colagem programática via clipboard text/html
    frag_path = out_html.with_suffix(".fragment.html")
    frag_path.write_text(fragment, encoding="utf-8")

    print(f"HTML completo : {out_html}")
    print(f"HTML fragment : {frag_path}")
    print("Midias e legendas:")
    for idx, item in enumerate(manifest, 1):
        print(f"  {idx}. [{item['role']}] {item['file']} -> {item['caption']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
