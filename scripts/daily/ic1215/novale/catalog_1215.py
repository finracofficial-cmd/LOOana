# -*- coding: utf-8 -*-
"""12/15 ユーザー「https://novale.jp/ ここのサイトの訴求がうちと似てる…深く分析してみて」
競合 novale.jp（Shopify）の公開の商品一覧（/products.json）を読む。
使い方: python3 -I catalog_1215.py <products_p1.json> <out.txt>
"""
import json, sys, re, collections, datetime
src, outp = sys.argv[1], sys.argv[2]
P = json.load(open(src, encoding='utf-8'))['products']
out = []
out.append(f"商品数 {len(P)}")
def d(s): return s[:10] if s else ''
rows = []
for p in P:
    vs = p['variants']
    prices = sorted({float(v['price']) for v in vs})
    cmp = sorted({float(v['compare_at_price']) for v in vs if v.get('compare_at_price')})
    avail = sum(1 for v in vs if v.get('available'))
    opts = [o['name'] for o in p.get('options', [])]
    vt = [v['title'] for v in vs][:6]
    rows.append(dict(id=p['id'], title=p['title'], handle=p['handle'], created=d(p.get('created_at')),
        published=d(p.get('published_at')), updated=d(p.get('updated_at')), type=p.get('product_type',''),
        vendor=p.get('vendor',''), tags=p.get('tags', []), prices=prices, cmp=cmp, nvar=len(vs), avail=avail,
        opts=opts, vt=vt, nimg=len(p.get('images', [])), body=len(p.get('body_html') or '')))
rows.sort(key=lambda r: r['published'] or r['created'], reverse=True)
# 公開月ごとの本数
m = collections.Counter((r['published'] or r['created'])[:7] for r in rows)
out.append("公開月ごとの本数: " + '・'.join(f"{k} {v}" for k, v in sorted(m.items())))
# 値段
pc = collections.Counter(r['prices'][0] for r in rows if r['prices'])
out.append("いちばん安いバリエーションの値段: " + '・'.join(f"{int(k):,}円 {v}本" for k, v in pc.most_common(15)))
ncmp = sum(1 for r in rows if r['cmp'])
out.append(f"比較対照価格（取り消し線の値段）がある商品 {ncmp}/{len(rows)}")
# 題名の頭
pre = collections.Counter((re.match(r'^(【[^】]*】)', r['title']).group(1) if re.match(r'^【', r['title']) else '（なし）') for r in rows)
out.append("題名の頭: " + '・'.join(f"{k} {v}" for k, v in pre.most_common(12)))
vend = collections.Counter(r['vendor'] for r in rows); out.append("vendor: " + '・'.join(f"{k} {v}" for k, v in vend.most_common(8)))
typ = collections.Counter(r['type'] for r in rows); out.append("product_type: " + '・'.join(f"{k or '（空）'} {v}" for k, v in typ.most_common(15)))
tg = collections.Counter(t for r in rows for t in r['tags']); out.append("タグ: " + '・'.join(f"{k} {v}" for k, v in tg.most_common(30)))
on = collections.Counter(o for r in rows for o in r['opts']); out.append("オプション名: " + '・'.join(f"{k} {v}" for k, v in on.most_common(12)))
# 数量セットのバリエーション
qty = [r for r in rows if any(re.search(r'(\d)\s*(個|本|枚|セット|点)', t) for t in r['vt'])]
out.append(f"バリエーション名に個数（2個・3枚 など）がある商品 {len(qty)}/{len(rows)}")
out.append("")
out.append("■ 全商品（公開日の新しい順）: 公開日｜題名｜値段｜取り消し線の値段｜バリエーション数（在庫あり）｜オプション｜画像数｜説明の長さ")
for r in rows:
    out.append(f"{r['published']}｜{r['title']}｜{'/'.join(f'{int(x):,}' for x in r['prices'])}｜{'/'.join(f'{int(x):,}' for x in r['cmp']) or '-'}｜{r['nvar']}（{r['avail']}）｜{','.join(r['opts'])}:{' / '.join(r['vt'][:4])}｜{r['nimg']}｜{r['body']:,}｜{r['handle']}")
open(outp, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out[:12]))
