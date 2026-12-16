"""Convert a Claude Docs read result (JSON with data.xml) to Markdown. Usage: doc2md.py in.json out.md"""
import json, sys, html, re
import xml.etree.ElementTree as ET

def inline(el):
    out = []
    if el.text: out.append(el.text)
    for c in el:
        t = inline(c)
        if c.tag == 'bold': t = f"**{t}**"
        elif c.tag == 'italic': t = f"*{t}*"
        elif c.tag == 'code': t = f"`{t}`"
        elif c.tag == 'link': t = f"[{t}]({c.get('href')})"
        elif c.tag == 'date': t = c.get('value', '')
        elif c.tag == 'mention': t = '@' + (c.get('name') or 'user')
        out.append(t)
        if c.tail: out.append(c.tail)
    return ''.join(out)

def block(el, depth=0):
    tag = el.tag
    if tag == 'paragraph':
        h = el.get('heading'); txt = inline(el).strip()
        return (('#' * int(h) + ' ') if h else '') + txt + '\n'
    if tag == 'list':
        lines = []
        for i, li in enumerate(el):
            mark = f"{i+1}." if el.get('kind') == 'ordered' else '-'
            parts = [block(c, depth + 1).strip() for c in li]
            lines.append('  ' * depth + f"{mark} " + ('\n' + '  ' * (depth + 1)).join(p for p in parts if p))
        return '\n'.join(lines) + '\n'
    if tag == 'table':
        rows = []
        for r in el:
            cells = [' '.join(block(p).strip() for p in c).replace('|', '\\|').replace('\n', ' ') for c in r]
            rows.append('| ' + ' | '.join(cells) + ' |')
            if len(rows) == 1: rows.append('|' + ' --- |' * len(cells))
        return '\n'.join(rows) + '\n'
    if tag == 'codeBlock':
        return '```' + (el.get('language') or '') + '\n' + ''.join(el.itertext()).rstrip() + '\n```\n'
    if tag == 'embed':
        return f"[embed: {el.get('kind') or el.get('type') or ''} {el.get('ref') or el.get('src') or ''}]\n"
    return ''.join(block(c, depth) for c in el)

raw = json.load(open(sys.argv[1], encoding='utf-8'))
t = json.loads(raw[0]['text']) if isinstance(raw, list) else raw
x = t['data']['xml']
root = ET.fromstring(x)
md = '\n'.join(block(c) for c in root)
open(sys.argv[2], 'w', encoding='utf-8').write(re.sub(r'\n{3,}', '\n\n', md))
print(len(md))
