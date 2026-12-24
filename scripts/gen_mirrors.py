#!/usr/bin/env python3
"""Regenerate .md mirrors + llms-full.txt from the html pages.

html is canonical; .md files are AI-agent consumption mirrors (linked via
<link rel="alternate" type="text/markdown">) and llms-full.txt is the RAG corpus.
Re-run after any html content edit: python3 scripts/gen_mirrors.py
"""
import re, glob, os, html as htmllib

BASE = 'https://fasttrack.vieschool.com/'
SKIP_LLMS_FULL = {'about.html','contact.html','privacy.html','terms.html','google69f1ce1af8bfe916.html'}


def drop_balanced(s, tag_pat):
    """Remove element starting at tag_pat through its matching close, counting nested divs."""
    out = s
    while True:
        m = re.search(tag_pat, out)
        if not m: break
        depth = 0
        i = m.start()
        j = i
        while j < len(out):
            mo = re.match(r'<div[^>]*>|</div>', out[j:])
            if mo:
                if mo.group(0) == '</div>':
                    depth -= 1
                    if depth == 0:
                        j += len(mo.group(0))
                        break
                else:
                    depth += 1
                j += len(mo.group(0))
            else:
                j += 1
        else:
            j = len(out)
        out = out[:i] + out[j:]
    return out

def strip_tags(s):
    s = re.sub(r'<br\s*/?>', ' ', s)
    # keep links as md links
    def linksub(m):
        href, inner = m.group(1), re.sub(r'<[^>]+>', '', m.group(2))
        href = htmllib.unescape(href)
        inner = htmllib.unescape(inner).strip()
        if not inner: return ''
        if href.startswith('#'): return inner
        return f'[{inner}]({href})'
    s = re.sub(r'<a\s+href="([^"]+)"[^>]*>(.*?)</a>', linksub, s, flags=re.S)
    s = re.sub(r'<strong>(.*?)</strong>', r'**\1**', s, flags=re.S)
    s = re.sub(r'<em>(.*?)</em>', r'*\1*', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = htmllib.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def convert_table(block):
    rows = []
    for tr in re.findall(r'<tr>(.*?)</tr>', block, re.S):
        cells = [strip_tags(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', tr, re.S)]
        if cells: rows.append(cells)
    if not rows: return ''
    out = []
    width = max(len(r) for r in rows)
    rows = [r + [''] * (width - len(r)) for r in rows]
    header = rows[0]
    out.append('| ' + ' | '.join(header) + ' |')
    out.append('|' + '|'.join(['---'] * width) + '|')
    for r in rows[1:]:
        out.append('| ' + ' | '.join(r) + ' |')
    return '\n'.join(out)

def convert(f):
    txt = open(f, encoding='utf8').read()
    # title: h1
    m = re.search(r'<h1[^>]*>(.*?)</h1>', txt, re.S)
    title = strip_tags(m.group(1)) if m else f
    # content region: div.wrap
    m = re.search(r'<div class="wrap">(.*)', txt, re.S)
    body = m.group(1) if m else txt
    # cut at footer/related nav if present
    body = re.split(r'<footer|</div>\s*<footer', body)[0]
    # drop figures, promo strips, scripts
    body = re.sub(r'<figure[^>]*>.*?</figure>', '', body, flags=re.S)
    body = drop_balanced(body, r'<div class="promo-strip"')
    body = re.sub(r'<script.*?</script>', '', body, flags=re.S)
    body = re.sub(r'<style.*?</style>', '', body, flags=re.S)

    out = []
    pos = 0
    token_re = re.compile(r'<(h2|h3|p|ul|ol|table|div class="faq")[^>]*>|<details>', re.S)
    # simpler: sequential block parse
    blocks = []
    i = 0
    # tokenize top-level elements in order
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>|<h3[^>]*>(.*?)</h3>|<p[^>]*>(.*?)</p>|<ul[^>]*>(.*?)</ul>|<ol[^>]*>(.*?)</ol>|<table[^>]*>(.*?)</table>|<details><summary>(.*?)</summary>(.*?)</details>', body, re.S):
        if m.group(1) is not None: blocks.append(('h2', strip_tags(m.group(1))))
        elif m.group(2) is not None: blocks.append(('h3', strip_tags(m.group(2))))
        elif m.group(3) is not None: blocks.append(('p', strip_tags(m.group(3))))
        elif m.group(4) is not None or m.group(5) is not None:
            lst = m.group(4) if m.group(4) is not None else m.group(5)
            items = [strip_tags(li) for li in re.findall(r'<li[^>]*>(.*?)</li>', lst, re.S)]
            blocks.append(('list', [x for x in items if x]))
        elif m.group(6) is not None: blocks.append(('table', convert_table(m.group(6))))
        elif m.group(7) is not None:
            q = strip_tags(m.group(7)); a = strip_tags(m.group(8))
            blocks.append(('faq', (q, a)))

    lines = [f'# {title}', '', '', f'> Markdown mirror of {BASE if f == "index.html" else BASE + f}', '']
    for kind, val in blocks:
        if not val: continue
        if kind == 'h2': lines += ['', f'## {val}', '']
        elif kind == 'h3': lines += ['', f'### {val}', '']
        elif kind == 'p': lines += [val, '']
        elif kind == 'list': lines += ['- ' + '\n- '.join(val), '']
        elif kind == 'table': lines += [val, '']
        elif kind == 'faq': lines += [f'**{val[0]}** — {val[1]}', '']
    md = '\n'.join(lines)
    md = re.sub(r'\n{4,}', '\n\n\n', md).strip() + '\n'
    return title, md

# generate all mirrors
skip_mirror = {'google69f1ce1af8bfe916.html'}
pages = []
for f in sorted(glob.glob('*.html')):
    if f in skip_mirror: continue
    title, md = convert(f)
    mdname = f.replace('.html', '.md')
    if f == 'index.html': mdname = 'index.md'
    open(mdname, 'w', encoding='utf8').write(md)
    pages.append((f, title, md))
    print(f"{mdname}: {len(md)} bytes")

# llms-full.txt: content pages only, alphabetical by filename (en then zh naturally)
corpus_pages = [(f, t, md) for f, t, md in pages if f not in SKIP_LLMS_FULL]
header = """# VieSchool Fast Track - full guide corpus

> Complete text of fasttrack.vieschool.com guides for citation and RAG ingestion.
> Independent travel-content project; booking links refer to AAL Fast Track.

---
"""
parts = [header]
for f, title, md in corpus_pages:
    # strip the mirror-note line inside corpus sections? keep - matches original format
    parts.append('\n' + md.strip() + '\n\n---')
full = '\n'.join(parts).strip() + '\n'
open('llms-full.txt', 'w', encoding='utf8').write(full)
print(f"\nllms-full.txt: {len(full)} bytes, {len(corpus_pages)} sections")
