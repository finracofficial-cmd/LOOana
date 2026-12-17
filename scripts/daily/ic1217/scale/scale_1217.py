# -*- coding: utf-8 -*-
"""12/17 20時台 ユーザー「そんな商品はあるか？」（＝倍率が高くて、予算を増やしても倍率が落ちにくい商品）
data/daily の実測だけ（新しい取得なし）。商品ごとに 7日ずつ（12/16 終わり）の 広告費/日・倍率・利益/日 を出し、
①広告費の段（〜1.5万／1.5〜3万／3〜5万／5万〜 円/日）ごとの倍率 ②いまの7日 ③直近12週の流れ を並べる。
倍率＝（売上−原価）÷広告費。商品に配らない広告費（カタログ全部（テスト））は入れない。12/14 は Meta の障害の日（最後の週に入る）。"""
import csv, sys, collections, datetime
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
PP = {n: {r['date']: r for r in g['series'](n)} for n in g['S']}
END = datetime.date(2026, 12, 16); START = datetime.date(2026, 6, 29)
weeks = []
e = END
while e - datetime.timedelta(6) >= START:
    weeks.append([(e - datetime.timedelta(k)).isoformat() for k in range(6, -1, -1)]); e -= datetime.timedelta(7)
weeks.reverse()
TIERS = [(0, 15000, '〜1.5万'), (15000, 30000, '1.5〜3万'), (30000, 50000, '3〜5万'), (50000, 10**9, '5万〜')]
LIVE = ['ナノガラス脱毛パッド', '伸縮ガラスクリーナー', 'スマートノーズEMS美顔器', 'W固定スマホ車載ホルダー', '4-in-1マルチクリーナー', 'ワイド水切りワイパー',
        '高見えレザードアポケット', '快適マジックインソール', 'クリアビューレインガードフィルム', '2WAY防眩サンバイザー', '360°マルチクリップ車載スマホホルダー']
out = []
def wk(n, w):
    rs = [PP[n][d] for d in w if d in PP[n]]
    ad = sum(r['ad'] for r in rs); gp = sum(r['sales'] - (r['cost'] or 0) for r in rs)
    return ad / 7, (gp / ad if ad > 0 else None), (gp - ad) / 7
res = {}
for n in PP:
    W = [(w[0], ) + wk(n, w) for w in weeks]
    W = [x for x in W if x[1] >= 3000 and x[2] is not None]      # 広告費 3,000円/日以上の週だけ
    if not W: continue
    res[n] = W
out.append('■ いま広告を出している商品: 広告費の段ごとの倍率（7日ずつ・6/29〜12/16・週の数｜まとめた倍率｜利益/日）')
for n in LIVE:
    if n not in res: out.append(f'  {n}: 記録なし'); continue
    W = res[n]; line = []
    for lo, hi, lab in TIERS:
        ws = [x for x in W if lo <= x[1] < hi]
        if not ws: line.append(f'{lab}: —'); continue
        ad = sum(x[1] for x in ws); pr = sum(x[3] for x in ws)
        line.append(f'{lab}: {len(ws)}週｜{(pr + ad) / ad:.2f}｜{pr / len(ws):+,.0f}')
    last = W[-1]
    out.append(f'  {n}\n     ' + '　'.join(line) + f'\n     いまの7日（{last[0][5:]}〜）広告費 {last[1]:,.0f}/日・倍率 {last[2]:.2f}・利益 {last[3]:+,.0f}/日')
out.append('')
out.append('■ 直近12週の流れ（週の始まり: 広告費/日｜倍率）')
for n in LIVE:
    if n not in res: continue
    W = [x for x in res[n] if x[0] >= weeks[-12][0]]
    out.append(f'  {n}: ' + '　'.join(f'{x[0][5:]} {x[1]/1000:.0f}千｜{x[2]:.2f}' for x in W))
out.append('')
out.append('■ 全商品（6/29〜）: 広告費 3万円/日以上で倍率 1.5 以上だった週の数（多い順）と、その週の 広告費/日・倍率・利益/日 のまとめ')
rows = []
for n, W in res.items():
    ws = [x for x in W if x[1] >= 30000]; ok = [x for x in ws if x[2] >= 1.5]
    if ws:
        ad = sum(x[1] for x in ok); pr = sum(x[3] for x in ok)
        rows.append((len(ok), len(ws), n, (ad / len(ok) if ok else 0), ((pr + ad) / ad if ok else 0), (pr / len(ok) if ok else 0), max(x[0] for x in ok) if ok else '—'))
for k, t, n, ad, r, pr, lastw in sorted(rows, reverse=True):
    out.append(f'  {n[:24]:24s} 3万円以上の週 {t:2d}・うち 1.5 以上 {k:2d}週｜広告費 {ad:8,.0f}/日・倍率 {r:.2f}・利益 {pr:+9,.0f}/日｜最後に当てはまった週 {lastw[5:] if lastw != "—" else "—"}〜')
# 上げた週と次の週: 広告費/日が前の週の1.2倍以上になった週で、倍率がどう動いたか（いまの商品11本・広告費 8,000円/日以上）
out.append('')
out.append('■ 広告費/日が前の週の 1.2倍以上に増えた週（いまの11商品・前の週が 8,000円/日以上・倍率 1.5 以上だった場合）: 倍率の動き')
ups = []
for n in LIVE:
    if n not in res: continue
    W = res[n]
    for a, b in zip(W, W[1:]):
        if (datetime.date.fromisoformat(b[0]) - datetime.date.fromisoformat(a[0])).days == 7 and a[1] >= 8000 and b[1] >= a[1] * 1.2 and a[2] >= 1.5:
            ups.append((n, a, b))
keep = sum(1 for n, a, b in ups if b[2] >= 1.5); more = sum(1 for n, a, b in ups if b[3] > a[3])
for n, a, b in ups:
    out.append(f'  {n[:22]:22s} {a[0][5:]}〜 {a[1]/1000:5.1f}千・{a[2]:.2f}・{a[3]:+8,.0f}/日 → {b[0][5:]}〜 {b[1]/1000:5.1f}千・{b[2]:.2f}・{b[3]:+8,.0f}/日')
out.append(f'  → {len(ups)}回のうち、増やした週も倍率 1.5 以上 {keep}回・利益/日が増えた {more}回')
open('scale_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
