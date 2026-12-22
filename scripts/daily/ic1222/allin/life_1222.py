# -*- coding: utf-8 -*-
"""12/22 昼 伸縮ガラスクリーナーの注文が減ったのは、この商品だけの形か。LOOTY で長く売れた商品を「出してから4週ずつ」で並べる（data/daily だけ・新しい取得なし）。
1人呼ぶ値段・押す人・見せる値段は Meta（4/1〜）、倍率は Shopify の売上と原価（6/29〜）。出し直しのキャンペーン（v2 など）は商品にまとめる。"""
import csv, sys, collections, datetime, re, statistics as st
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
PP = {n: {r['date']: r for r in g['series'](n)} for n in g['S']}
AD = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0]))
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    c = re.sub(r'\s*[vV]\d+$', '', r['campaign']).strip()
    a = AD[c][r['date']]; a[0] += float(r['cost'] or 0); a[1] += int(float(r['imp'] or 0)); a[2] += int(float(r['link_clicks'] or 0))
W = [('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', '2026-09-07', ''), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', '2026-05-10', ''), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', '2026-08-01', ''), ('快適マジックインソール', '快適マジックインソール', '2026-08-11', ''),
     ('高見えレザーヘッドレストフック', '高見えレザーヘッドレストフック', '2026-09-09', ''), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', '2026-10-04', ''), ('ワイド水切りワイパー', 'ワイド水切りワイパー', '2026-11-04', ''), ('マグネットドアクッション', 'マグネットドアクッション', '2026-10-31', ''), ('伸縮ワックス洗車ブラシ', '伸縮ワックス洗車ブラシ', '2026-10-23', ''),
     ('形状記憶日傘', '形状記憶日傘', '2026-04-18', '夏物'), ('害虫ブロッカー', '害虫ブロッカー', '2026-06-07', '夏物'), ('4WAY 取り付けOK 小型瞬間冷却ハンディファン', '4WAY', '2026-05-26', '夏物')]
out = []; O = out.append
O('# 出してから4週（28日）ずつ: 広告費/日｜1人呼ぶ値段（最初の4週を1として）｜押す人/1,000回｜1,000回見せる値段｜倍率（売上の記録は 6/29〜）')
END = '2026-12-21'
for camp, prod, s0, note in W:
    s = datetime.date.fromisoformat(s0); base = None; line = []
    k = 0
    while (s + datetime.timedelta(28 * k)).isoformat() <= END:
        ds = [(s + datetime.timedelta(28 * k + j)).isoformat() for j in range(28)]; ds = [d for d in ds if d <= END]
        c, i, l = (sum(AD[camp][d][q] for d in ds if d in AD[camp]) for q in range(3)); nd = sum(1 for d in ds if d in AD[camp] and AD[camp][d][0] > 0)
        k += 1
        if nd < 7 or l < 100: continue
        cp = c / l; base = base or cp
        ps = [PP[prod][d] for d in ds if prod in PP and d in PP[prod] and d >= '2026-06-29']
        a = sum(r['ad'] for r in ps); gp = sum(r['sales'] - (r['cost'] or 0) for r in ps); full = len([d for d in ds if d >= '2026-06-29']) >= 21
        line.append(f"{4*(k-1)+1}〜{4*k}週目{'' if len(ds)==28 else f'（{len(ds)}日）'}: {c/nd/1000:.1f}千｜{cp:.0f}円（×{cp/base:.2f}）｜{l/i*1000:.1f}人｜{c/i*1000:,.0f}円｜{gp/a:.2f}" if a and full else f"{4*(k-1)+1}〜{4*k}週目{'' if len(ds)==28 else f'（{len(ds)}日）'}: {c/nd/1000:.1f}千｜{cp:.0f}円（×{cp/base:.2f}）｜{l/i*1000:.1f}人｜{c/i*1000:,.0f}円｜—")
    O(f"■ {camp}（{s0[5:]}〜{('・' + note) if note else ''}）"); [O('    ' + x) for x in line]
open('life_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
