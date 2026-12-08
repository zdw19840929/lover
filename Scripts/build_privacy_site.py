#!/usr/bin/env python3
"""Build the public website and bundled native documents from the same four sources."""
import argparse
import html
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'PrivacySite' if (ROOT / 'PrivacySite').is_dir() else ROOT
LANGUAGES = {'en': 'English', 'ja': '日本語', 'zh-Hans': '简体中文', 'zh-Hant': '繁體中文'}
DOCUMENTS = ('privacy', 'terms', 'support')


def current_attribute(value, selected):
    return ' aria-current="page"' if value == selected else ''


def rich(text):
    escaped = html.escape(text)
    return re.sub(r'\[([^\]]+)\]\((https://[^\s)]+|mailto:[^\s)]+)\)',
                  r'<a href="\2">\1</a>', escaped)


def render(content, document, base):
    language, site = content['language'], content['site']
    documents = content['documents']
    current = documents.get(document)
    title = current['title'] if current else site['title']
    summary = current['summary'] if current else site['intro']
    suffix = f'{document}/' if document else ''
    language_links = ''.join(
        f'<a href="{base}/{code}/{suffix}" lang="{code}" hreflang="{code}"'
        f'{current_attribute(code, language)}>{label}</a>'
        for code, label in LANGUAGES.items())
    navigation = ''.join(f'<a href="{base}/{language}/{key}/"'
                         f'{current_attribute(key, document)}>{html.escape(value["title"])}</a>'
                         for key, value in documents.items())
    if current:
        toc = ''.join(f'<a href="#section-{i}">{html.escape(section["title"])}</a>'
                      for i, section in enumerate(current['sections']))
        body = ''.join(f'<section id="section-{i}"><h2>{html.escape(section["title"])}</h2>'
                       + ''.join(f'<p>{rich(paragraph)}</p>' for paragraph in section['paragraphs'])
                       + '</section>' for i, section in enumerate(current['sections']))
        main = f'<div class="reading-layout"><aside aria-label="{site["navigation"]}"><p class="eyebrow">{site["navigation"]}</p>{toc}</aside><article>{body}</article></div>'
    else:
        cards = ''.join(f'<a class="document-card {key}" href="{base}/{language}/{key}/">'
                        f'<span class="card-mark" aria-hidden="true">{mark}</span><h2>{html.escape(documents[key]["title"])}</h2>'
                        f'<p>{html.escape(documents[key]["summary"])}</p></a>'
                        for key, mark in zip(DOCUMENTS, ('◈', '≡', '✳')))
        main = f'<div class="document-grid">{cards}</div>'
    return f'''<!doctype html>
<html lang="{language}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><title>{html.escape(title)} · Pibbu</title>
<meta name="description" content="{html.escape(summary, quote=True)}">
<link rel="stylesheet" href="{base}/styles.css"><link rel="icon" type="image/svg+xml" href="{base}/brand.svg"></head>
<body><a class="skip" href="#main">{html.escape(site['navigation'])}</a>
<div class="shell"><header><a class="brand" href="{base}/{language}/" aria-label="Pibbu · {html.escape(site['home'])}"><img src="{base}/brand.svg" width="46" height="46" alt=""><span>Pibbu</span></a>
<nav class="languages" aria-label="{site['language']}">{language_links}</nav></header>
<nav class="documents" aria-label="Pibbu">{navigation}</nav>
<main id="main"><div class="hero"><p class="eyebrow">DAWEI · PIBBU</p><h1>{html.escape(title)}</h1><p class="summary">{html.escape(summary)}</p><p class="date">{site['updatedLabel']} <time datetime="{content['updated']}">{content['updated']}</time></p></div>{main}
<section class="contact"><div><h2>{html.escape(site['contactTitle'])}</h2><p>{html.escape(site['contactBody'])}</p></div><a class="contact-button" href="mailto:{content['email']}">{html.escape(site['contactAction'])}</a></section></main>
<footer><span>© {content['updated'][:4]} DAWEI · Pibbu</span><a href="mailto:{content['email']}">{content['email']}</a></footer></div></body></html>
'''


def build():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-path', default='/lover')
    args = parser.parse_args()
    base = args.base_path.rstrip('/')
    output = SITE / 'docs'
    output.mkdir(parents=True, exist_ok=True)
    bundled = ROOT / 'App/Resources/Legal' if (ROOT / 'App').is_dir() else None
    if bundled:
        bundled.mkdir(parents=True, exist_ok=True)
    for source in (SITE / 'static').iterdir():
        if source.is_dir(): shutil.copytree(source, output / source.name, dirs_exist_ok=True)
        else: shutil.copyfile(source, output / source.name)
    for code in LANGUAGES:
        source = SITE / 'content' / f'{code}.json'
        content = json.loads(source.read_text())
        assert content['language'] == code
        assert content['operator'] == 'DAWEI' and content['email'] == 'dw19840929@foxmail.com'
        for key in DOCUMENTS:
            document = content['documents'][key]
            assert document['title'] and document['summary'] and document['sections']
            assert all(section['title'] and section['paragraphs'] for section in document['sections'])
        if bundled:
            shutil.copyfile(source, bundled / f'legal-{code}.json')
        for document in (None, *DOCUMENTS):
            path = output / code
            if document:
                path /= document
            path.mkdir(parents=True, exist_ok=True)
            (path / 'index.html').write_text(render(content, document, base))
            if code == 'en':
                alias = output / document if document else output
                alias.mkdir(parents=True, exist_ok=True)
                (alias / 'index.html').write_text(render(content, document, base))
    (output / '.nojekyll').touch()
    print('Built 20 document pages, 1 invitation landing page' + (' and 4 identical offline documents.' if bundled else '.') + ' Invitation JavaScript stays local; no analytics or cookies.')


if __name__ == '__main__':
    build()
