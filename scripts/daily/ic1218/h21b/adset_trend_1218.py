# -*- coding: utf-8 -*-
"""12/18 21時台 ユーザー「CTR 下がった？来た人の CVR が下がった？」に答える用。
保存済みの data/daily/daily_ad_video.csv（広告ごと日ごと・Meta）と daily_utm_content.csv（広告の印つきの注文・Shopify）だけで、
広告セットごとに 見せる値段・クリック率・1人呼ぶ値段・見た人が押す割合・来た100人の注文・売上÷広告費 を週ごとと日ごとに並べる。新しい取得なし。"""
import csv, collections, sys
sys.path.insert(0, 'scripts')
AD = {}
M = collections.defaultdict(lambda: [0.0, 0, 0, 0])   # (campaign, adset, date) -> cost, imp, clk, v3
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] < '2026-11-13': continue
    k = (r['campaign'], r['adset'])
    AD[r['ad_id']] = k
    m = M[k + (r['date'],)]
    m[0] += float(r['cost'] or 0); m[1] += int(float(r['imp'] or 0)); m[2] += int(float(r['link_clicks'] or 0)); m[3] += int(float(r['video_3s'] or 0))
ALIAS = {'52575817432012': ('W固定スマホ車載ホルダー', None), '52575817434812': ('W固定スマホ車載ホルダー', None)}
# 主の広告セット名を探す
for (c, a, d) in list(M):
    if c == 'W固定スマホ車載ホルダー' and 'sab' not in a: ALIAS = {k: (c, a) for k in ALIAS}; break
U = collections.defaultdict(lambda: [0, 0])
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    k = AD.get(r['utm_content']) or ALIAS.get(r['utm_content'])
    if not k: continue
    u = U[k + (r['date'],)]
    u[0] += int(r['orders']); u[1] += int(float(r['gross'])) - int(float(r['disc']))
TARGET = [('ナノガラス脱毛パッド', None), ('伸縮ガラスクリーナー', None), ('W固定スマホ車載ホルダー', None), ('快適マジックインソール', None),
          ('高見えレザードアポケット', None), ('クリアビューレインガードフィルム', None)]
sets = sorted({(c, a) for (c, a, d) in M if any(c.startswith(t[0]) for t in TARGET)})
WEEKS = [('11/20〜26', '2026-11-20', '2026-11-26'), ('11/27〜12/03', '2026-11-27', '2026-12-03'),
         ('12/04〜12/10', '2026-12-04', '2026-12-10'), ('12/11〜12/17', '2026-12-11', '2026-12-17')]
DAYS = [('12/' + d[-2:], d, d) for d in ['2026-12-13', '2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17']]
def agg(k, a, b):
    c = i = l = v = o = s = 0
    for (cc, aa, d), m in M.items():
        if (cc, aa) == k and a <= d <= b: c += m[0]; i += m[1]; l += m[2]; v += m[3]
    for (cc, aa, d), u in U.items():
        if (cc, aa) == k and a <= d <= b: o += u[0]; s += u[1]
    return c, i, l, v, o, s
def line(lab, t):
    c, i, l, v, o, s = t
    if c < 1000: return f"  {lab}: 広告費 {c:,.0f}（少ない）"
    return (f"  {lab}: 広告費 {c:,.0f}・見せる値段 {c/i*1000:,.0f}円・クリック率 {l/i:.2%}・1人呼ぶ値段 {c/l:.0f}円・"
            f"見た人が押す {l/v:.1%}・来た100人の注文 {o/l*100:.2f}件（{o}件）・売上÷広告費 {s/c:.2f}") if l and v else f"  {lab}: 広告費 {c:,.0f}"
out = ['# 広告セットごとの週・日の流れ（11/20〜12/17・Meta と Shopify の印つきの注文・保存済みのファイルだけ）',
       '# 来た100人の注文＝広告の印つきの注文 ÷ リンククリック。印の無い注文（2個目の来訪など）は入らないので、商品全体の数より少なく出る']
for k in sets:
    tot = agg(k, '2026-11-20', '2026-12-17')
    if tot[0] < 5000: continue
    out.append(f"\n■ {k[0]}｜{k[1]}")
    for lab, a, b in WEEKS: out.append(line(lab, agg(k, a, b)))
    out.append('  （日ごと）')
    for lab, a, b in DAYS: out.append(line(lab, agg(k, a, b)))
open('scripts/daily/ic1218/h21b/adset_trend_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
