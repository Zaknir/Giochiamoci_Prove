#!/usr/bin/env python3
"""Generate static news pages and the news section of the home page."""

import copy
import re
import sys
import tomllib
from datetime import date
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlsplit

from markdown_it import MarkdownIt


ROOT = Path(__file__).resolve().parents[1]
SITE_NAME = "Giochiamoci!"
START = "        <!-- NEWS:INIZIO -->"
END = "        <!-- NEWS:FINE -->"
MARKDOWN = MarkdownIt("commonmark", {"html": True})


def read_news(path):
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^\+\+\+\s*$", text, maxsplit=2)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError(f"{path}: metadati TOML delimitati da +++ mancanti")
    metadata = tomllib.loads(parts[1])
    title = metadata.get("titolo")
    published = metadata.get("data")
    destination = metadata.get("percorso")
    if not isinstance(title, str) or not title.strip() or type(published) is not date:
        raise ValueError(f"{path}: titolo e data non validi")
    if not isinstance(destination, str) or not re.fullmatch(
        r"articoli/[0-9]{4}/[a-z0-9]+(?:-[a-z0-9]+)*\.html", destination
    ):
        raise ValueError(f"{path}: percorso articolo non valido")
    if PurePosixPath(destination).parts[1] != str(published.year):
        raise ValueError(f"{path}: anno del percorso diverso dalla data")
    for key in ("etichetta", "titolo_pagina", "descrizione"):
        if key in metadata and (not isinstance(metadata[key], str) or not metadata[key].strip()):
            raise ValueError(f"{path}: {key} non valido")
    tokens = MARKDOWN.parse(parts[2].strip())
    if len(tokens) < 3 or tokens[0].type != "paragraph_open" or tokens[1].type != "inline":
        raise ValueError(f"{path}: il contenuto deve iniziare con un paragrafo di anteprima")
    if any(token.type == "html_inline" for token in tokens[1].children or []):
        raise ValueError(f"{path}: usa Markdown, non HTML, nell'anteprima")
    return metadata, tokens


def home_preview(tokens, destination):
    inline = copy.deepcopy(tokens[1])
    for token in inline.children or []:
        if token.type in ("link_open", "image"):
            attribute = "href" if token.type == "link_open" else "src"
            value = token.attrGet(attribute)
            if value and not urlsplit(value).scheme and not value.startswith("//"):
                token.attrSet(attribute, urljoin(destination, value))
    return MARKDOWN.renderer.renderInline(inline.children or [], MARKDOWN.options, {})


def render_body(tokens):
    tokens = copy.deepcopy(tokens)
    # Standalone raw HTML links in migrated articles retain their original layout.
    for i in range(len(tokens) - 2):
        if (tokens[i].type == "paragraph_open" and tokens[i + 1].type == "inline"
                and tokens[i + 2].type == "paragraph_close"
                and re.fullmatch(r'<a\s[^>]+>.*</a>(?:\s*<br\s*/?>)*'
                                 r'(?:\s*<a\s[^>]+>.*</a>)*',
                                 tokens[i + 1].content, re.DOTALL)):
            tokens[i].hidden = True
            tokens[i + 2].hidden = True
    return MARKDOWN.renderer.render(tokens, MARKDOWN.options, {}).strip()


def article_html(metadata, tokens):
    path = PurePosixPath(metadata["percorso"])
    prefix = "../" * len(path.parent.parts)
    title = escape(metadata["titolo"], quote=False)
    page_title = escape(f'{metadata.get("titolo_pagina", metadata["titolo"])} | {SITE_NAME}', quote=False)
    head = [
        "<!DOCTYPE html>",
        '<html lang="it">',
        "<head>",
        '    <meta charset="UTF-8">',
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f'    <link rel="stylesheet" href="{prefix}style.css">',
        f'    <script src="{prefix}componenti.js?v=2.2" defer></script>',
        f"    <title>{page_title}</title>",
    ]
    if metadata.get("descrizione"):
        head.append(f'    <meta name="description" content="{escape(metadata["descrizione"], quote=True)}">')
    body = "\n".join(f"            {line}" for line in render_body(tokens).splitlines())
    return "\n".join(head + [
        "</head>", "<body>", "    <header-sito></header-sito>", "    <main>",
        "        <section>", f"            <h2>{title}</h2>", body,
        "        </section>", "    </main>", "    <footer-sito></footer-sito>",
        "</body>", "</html>", "",
    ])


def home_section(metadata, tokens):
    path = PurePosixPath(metadata["percorso"])
    section_id = f"{path.stem}_{path.parent.name}"
    title = escape(metadata["titolo"], quote=False)
    label = escape(metadata.get("etichetta", f"Leggi {metadata['titolo']}"), quote=False)
    preview = home_preview(tokens, str(path))
    return "\n".join([
        f'        <section id="{section_id}">',
        f"            <h3>{title}</h3>",
        f"            <p>{preview}</p>",
        f'            <p><a href="{path}">{label}</a></p>',
        '            <div class="top-link-box">',
        '                <a href="#top">Torna su</a>',
        "            </div>",
        "        </section>",
    ])


def main():
    if sys.argv[1:] not in ([], ["--check"]):
        raise ValueError("uso: python scripts/generate_news.py [--check]")
    sources = sorted(path for path in (ROOT / "content").rglob("*.md")
                     if path.name != "!_template.md")
    if not sources:
        raise ValueError("nessun file Markdown trovato in content/")
    news = [read_news(path) for path in sources]
    paths = [item[0]["percorso"] for item in news]
    if len(paths) != len(set(paths)):
        raise ValueError("due news hanno lo stesso percorso")
    news.sort(key=lambda item: (item[0]["data"], item[0]["percorso"]), reverse=True)

    index_path = ROOT / "index.html"
    index = index_path.read_text(encoding="utf-8")
    if index.count(START) != 1 or index.count(END) != 1 or index.index(START) >= index.index(END):
        raise ValueError("delimitatori NEWS mancanti o non validi in index.html")
    before, remainder = index.split(START, 1)
    _, after = remainder.split(END, 1)
    sections = "\n".join(home_section(metadata, tokens) for metadata, tokens in news)
    outputs = {index_path: before + START + "\n" + sections + "\n" + END + after}
    for metadata, tokens in news:
        outputs[ROOT / metadata["percorso"]] = article_html(metadata, tokens)

    changed = []
    for path, content in outputs.items():
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            changed.append(path.relative_to(ROOT).as_posix())
            if "--check" not in sys.argv:
                path.parent.mkdir(parents=True, exist_ok=True)
                newline = "\r\n" if path.exists() and b"\r\n" in path.read_bytes() else "\n"
                path.write_text(content, encoding="utf-8", newline=newline)
    if changed:
        print(("Da generare: " if "--check" in sys.argv else "Aggiornati: ") + ", ".join(changed))
    return 1 if changed and "--check" in sys.argv else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, tomllib.TOMLDecodeError) as error:
        print(f"Errore: {error}", file=sys.stderr)
        sys.exit(1)
