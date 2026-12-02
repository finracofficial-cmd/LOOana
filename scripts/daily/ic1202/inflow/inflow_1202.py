# -*- coding: utf-8 -*-
"""12/02 ユーザー「流入を増やす施策、特に広告以外とかないのかな」「Google のマーチャントセンターは承認されてクリックも観測できてる」
入力: Shopify（11/2〜12/1 の30日・来訪と注文の入口別・着いたページの種類・検索からの来訪の週ごと）"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
R = lambda f: json.load(open(D + f, encoding='utf-8'))['rows']
L = []; P = L.append
s = R('sess_referrer_1102_1201_raw.json'); tot = sum(int(r[2]) for r in s)
g = {}
for src, name, n, cart, done in s:
    k = {'social': 'SNS（Instagram・Facebook・TikTok。広告のクリックが大半）', 'direct': '入口なし（direct）', 'search': '検索（Google・Yahoo!・Bing など）', 'email': 'メール'}.get(src, 'そのほか（Threads・Shopify など）')
    a = g.setdefault(k, [0, 0, 0]); a[0] += int(n); a[1] += int(cart); a[2] += int(done)
P(f'■ 来訪の入口（11/2〜12/1・合計 {tot:,}）')
for k, (n, c, d) in sorted(g.items(), key=lambda x: -x[1][0]): P(f'  {k}: {n:,}（{n/tot*100:.1f}%）・カート {c:,}・買った {d:,}（{d/n*100:.2f}%）')
for src, name, n, cart, done in s:
    if src in ('search', 'email') or name in ('tiktok', 'threads'): P(f'    {src}/{name}: 来訪 {int(n):,}・カート {cart}・買った {done}')
o = R('sales_referrer_1102_1201_raw.json'); ot = sum(int(r[2]) for r in o)
P(f'■ 注文の入口（11/2〜12/1・{ot:,}注文）')
for src, name, n, gs in o: P(f'  {src or "（空）"}/{name or "（空）"}: {int(n):,}注文（{int(n)/ot*100:.1f}%）・売上（値引前）{int(float(gs)):,}')
srch = sum(int(r[2]) for r in o if r[0] == 'search'); P(f'  → 検索からの注文 {srch}件＝{srch/ot*100:.1f}%・1日 {srch/30:.1f}件')
P('■ 検索から来た来訪（週ごと・月曜はじまり。11/30 の週は 11/30〜12/1 の2日）')
for w, n, c, d in R('sess_search_weekly_0928_1201_raw.json'): P(f'  {w}〜: 来訪 {int(n):,}・カート {c}・買った {d}')
P('■ 着いたページの種類（11/2〜12/1）')
for t, n, d in R('sess_landing_type_1102_1201_raw.json')[:6]: P(f'  {t or "（空）"}: 来訪 {int(n):,}・買った {d}')
u = R('sess_utm_1102_1201_raw.json'); fb = sum(int(r[3]) for r in u if r[0] == 'facebook' and r[1] == 'paid')
P(f'■ utm_source=facebook・utm_medium=paid の来訪（上位30行の合計）: {fb:,}＝Meta 広告のクリックで着いた来訪。Google の utm を付けた来訪は上位30行に無い')
open(D + 'inflow_1202.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
