# -*- coding: utf-8 -*-
"""公開した Q&A 記事が、作った変数と同じ中身で、公開ページに出ているかを確かめる（2026-12-16）。
使い方: python3 -I qa_verify.py <outdir> <created.json>
  created.json … graphql で読み直した記事の一覧 {"nodes":[{"handle","title","summary","tags","isPublished","body","author":{"name"},"blog":{"handle"},"metafields":{"nodes":[{"key","value"}]}}]}
公開ページは1本ずつ5秒あけて開く（お店の接続確認で止められないように）。"""
import json, re, sys, os, html, time, subprocess, urllib.parse
out, created = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
nodes = created.get('nodes') or created['data']['nodes']
norm = lambda s: re.sub(r'>\s+<', '><', s.replace('\n', '')).strip()
pieces = lambda s: [html.unescape(t.strip()) for t in re.split(r'<[^>]+>', re.sub(r'<style>.*?</style>', '', s, flags=re.S)) if len(t.strip()) >= 8]
ok_all = True
for nd in nodes:
    h = nd['handle']; vf = f'{out}/vars_{h}.json'
    if not os.path.exists(vf):
        continue
    a = json.load(open(vf, encoding='utf-8'))['article']
    mf = {m['key']: m['value'] for m in nd['metafields']['nodes']}
    same = dict(本文=norm(nd['body']) == norm(a['body']), 題=nd['title'] == a['title'], 要約=nd['summary'] == a['summary'],
                タグ=sorted(nd['tags']) == sorted(a['tags']), SEO題=mf.get('title_tag') == a['metafields'][0]['value'],
                SEO説明=mf.get('description_tag') == a['metafields'][1]['value'], 公開=nd['isPublished'] is True, 著者=nd['author']['name'] == 'LOOTY')
    url = 'https://looty-japan.com/blogs/' + urllib.parse.quote(nd['blog']['handle']) + '/' + h
    pf = f'{out}/pub_{h}.html'
    code = subprocess.run(['curl', '-s', '-L', '-m', '40', '-o', pf, '-w', '%{http_code}', url], capture_output=True, text=True).stdout
    page = html.unescape(open(pf, encoding='utf-8', errors='replace').read()) if os.path.exists(pf) else ''
    ps = pieces(a['body']); miss = [t for t in ps if t not in page]
    ok = all(same.values()) and code == '200' and not miss
    ok_all &= ok
    print(f"{'OK' if ok else 'NG'} {h}\n  {url}\n  登録の一致: {' '.join(f'{k}={v}' for k, v in same.items())}\n  公開ページ: HTTP {code}・本文の文 {len(ps) - len(miss)}/{len(ps)}" + (f"\n  出ていない文: {miss[:3]}" if miss else ''))
    time.sleep(5)
sys.exit(0 if ok_all else 1)
