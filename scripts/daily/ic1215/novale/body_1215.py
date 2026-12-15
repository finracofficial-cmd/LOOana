# -*- coding: utf-8 -*-
"""novale.jp の商品説明（body_html）の見出しと文の並びを抜き出す。
使い方: python3 -I body_1215.py <products_p1.json> <handle> [<handle> ...]
"""
import json, sys, re, html
P = {p['handle']: p for p in json.load(open(sys.argv[1], encoding='utf-8'))['products']}
for h in sys.argv[2:]:
    p = P[h]
    b = p['body_html'] or ''
    print('=' * 20, p['title'])
    # タグを区切りにして、見出し・段落・画像の順に並べる
    for m in re.finditer(r'<(h[1-6]|p|li|img|strong|table|tr)[^>]*>(.*?)(?=<(?:/?(?:h[1-6]|p|li|div|table|tr|img)[ >]))', b, re.S):
        tag, inner = m.group(1), m.group(2)
        if tag == 'img':
            alt = re.search(r'alt="([^"]*)"', m.group(0)); print('  [画像]', (alt.group(1) if alt else '')[:60]); continue
        t = html.unescape(re.sub(r'<[^>]+>', '', inner)).strip()
        if t: print(f"  <{tag}> {t[:160]}")
