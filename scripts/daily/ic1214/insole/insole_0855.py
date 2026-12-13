# -*- coding: utf-8 -*-
"""12/14 08:5x ユーザー「インソールあたり始めたね」。快適マジックインソール v4-2 の広告A・B を、出してから今朝までで並べる。
入力: meta_insole_1213_1214_raw.json（Meta 広告ごと日ごと）・shop_insole_1213_1214_raw.json（Shopify 注文〔印〕・来訪）・orders_1213_15_raw.json（注文の明細）
原価は scripts/daily/w1213.py の COST を読む（数字を書き写さない）"""
import json, re, collections, io, contextlib
src = open('../../w1213.py', encoding='utf-8').read()
COST = int(re.search(r"'快適マジックインソール':(\d+)", src).group(1))
f = lambda s: 0.0 if s in ('null', '', None) else float(s)
m = json.load(open('meta_insole_1213_1214_raw.json'))['data']['data'].splitlines()[1:]
A = collections.defaultdict(lambda: [0.0]*6)
for l in m:
    c = [x.strip('"') for x in l.strip().split(',')]
    key = (c[2], c[3]); a = A[key]
    for i, v in enumerate(c[5:11]): a[i] += f(v)
s = json.load(open('shop_insole_1213_1214_raw.json'))['data']
o = json.load(open('orders_1213_15_raw.json'))['data']['orders']['nodes']
ins = []
for n in o:
    q = sum(x['quantity'] for x in n['lineItems']['nodes'] if 'インソール' in x['title'])
    if not q: continue
    j = n['customerJourneySummary']; lv = (j.get('lastVisit') or {}).get('utmParameters') or {}
    ins.append((n['name'], n['createdAt'], q, float(n['totalPriceSet']['shopMoney']['amount']), lv.get('content'), j['ready']))
out = []; P = out.append
P('■ 快適マジックインソール v4-2（12/13 11:21〜・12/14 08:5x 取得・12/14 は途中）')
for (ad_set, ad), (cost, imp, clk, v3, atc, pur) in sorted(A.items()):
    if not cost: continue
    P(f"  {ad_set} 広告{ad}: 広告費 {cost:,.0f}・表示 {imp:,.0f}・クリック {clk:.0f}・クリック率 {clk/imp:.2%}・1人 {cost/clk:.0f}円・3秒まで見た {v3/imp:.1%}・見た人が押す {clk/v3:.1%}・Meta カート {atc:.0f}・購入 {pur:.0f}")
P('■ インソールの注文（12/13 15時〜）')
for r in ins: P(f"  {r[0]} {r[1]} {r[2]}個 {r[3]:,.0f}円 印={r[4]} 経路の確定={r[5]}")
P('■ 来訪（Shopify・このキャンペーン）')
for r in s['c']['tableData']['rows']: P(f"  {r['day']} {r['utm_content']}: 来訪 {r['sessions']}・カート {r['sessions_with_cart_additions']}・決済画面 {r['sessions_that_reached_checkout']}・購入 {r['sessions_that_completed_checkout']}")
# 広告B の通算（印のある注文＋印がまだ付いていない注文を分けて）
cost, imp, clk, v3, atc, pur = A[('快適マジックインソール v4-2', 'B')]
tag = [r for r in ins if r[4] == '52592594340212']; untag = [r for r in ins if r[4] is None]
def gp(rows): return sum(r[3] for r in rows) - COST * sum(r[2] for r in rows)
P(f"■ 広告B の通算: 広告費 {cost:,.0f}・クリック {clk:.0f}・1人 {cost/clk:.0f}円・見た人が押す {clk/v3:.1%}")
P(f"  印のある注文 {len(tag)}件 {sum(r[2] for r in tag)}個: 粗利 {gp(tag):,.0f}・倍率 {gp(tag)/cost:.2f}・利益 {gp(tag)-cost:+,.0f}")
P(f"  印がまだ付いていない {len(untag)}件も足すと {len(tag)+len(untag)}件 {sum(r[2] for r in tag+untag)}個: 粗利 {gp(tag+untag):,.0f}・倍率 {gp(tag+untag)/cost:.2f}・利益 {gp(tag+untag)-cost:+,.0f}")
ca = A[('快適マジックインソール v4-2', 'A')][0]
P(f"■ 広告セット v4-2 全体（A を含む）: 広告費 {cost+ca:,.0f}・クリック {clk+A[('快適マジックインソール v4-2','A')][2]:.0f}・1人 {(cost+ca)/(clk+A[('快適マジックインソール v4-2','A')][2]):.0f}円・倍率 {gp(tag+untag)/(cost+ca):.2f}（印なし含む）")
open('insole_0855.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# 注文数が偶然で出るか（来訪あたり購入の割合は、insole_ctr_1212.txt の v3 の時期の値を読む）
import math
t = open('../../ic1212/insole_ctr/insole_ctr_1212.txt', encoding='utf-8').read()
def pois_ge(k, lam): return 1 - sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k))
vis = sum(int(r['sessions']) for r in s['c']['tableData']['rows'] if r['utm_content'] == '52592594340212')
n = len(tag) + len(untag)
for lab, pat in (('v3 1〜2週目', r'v3 1〜2週目[^\n]*?([\d.]+)%（'), ('v3 3〜4週目', r'v3 3〜4週目[^\n]*?([\d.]+)%（')):
    mm = re.search(pat, t)
    if mm:
        p = float(mm.group(1)) / 100
        P(f"■ 広告B の来訪 {vis} で {n}注文以上: {lab}の割合 {p:.2%} なら見込み {vis*p:.1f}件・{n}件以上 {pois_ge(n, vis*p):.0%}")
open('insole_0855.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out[-3:]))
