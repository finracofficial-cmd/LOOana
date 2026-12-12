# -*- coding: utf-8 -*-
"""12/12 15時台 ユーザー「爪やすり止めた方がいい？／マジックインソールは一応動画変えた方がいい？てかなんでうれなくなった？」。
入力: meta_insole_age_gender_1116_1211_raw.json（快適マジックインソール v3・日×年代×性別）・meta_reach_cum_1116_raw.json（11/16 からの累計の到達）
・shop_products_insole_nail_raw.json（商品の状態・在庫）・shop_insole_variant_week_raw.json（色×サイズ別の週の売上）・../nail_insole/shop_funnel_nail_insole_raw.json（印つきの来訪 → 購入）
・data/daily/*.csv。数字はこのスクリプトに書かない。"""
import json, collections, math, csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = []
def P(s=''): print(s); out.append(s)
f = lambda s: 0.0 if s in ('null', '') else float(s)
AG = json.load(open('meta_insole_age_gender_1116_1211_raw.json'))['data']
rows = []
for l in AG.splitlines()[1:]:
    p = l.strip().split(',')
    if p[1] == 'Unknown' or p[2] == 'unknown': continue
    rows.append((p[0], p[1], p[2], f(p[3]), f(p[4]), f(p[5]), f(p[6]), f(p[7])))
WK = [('1週目 11/16〜22', '2026-11-16', '2026-11-22'), ('2週目 11/23〜29', '2026-11-23', '2026-11-29'), ('3週目 11/30〜12/06', '2026-11-30', '2026-12-06'), ('4週目 12/07〜11', '2026-12-07', '2026-12-11')]
def grp(a, g): return ('45歳以上' if a in ('45-54', '55-64', '65+') else '44歳以下') + '・' + ('女性' if g == 'female' else '男性')
G = ['45歳以上・女性', '45歳以上・男性', '44歳以下・女性', '44歳以下・男性']
T = {}
for name, a, b in WK:
    c = collections.defaultdict(lambda: [0.0] * 5)
    for d, ag, ge, co, im, cl, at, pu in rows:
        if a <= d <= b:
            x = c[grp(ag, ge)]; x[0] += co; x[1] += im; x[2] += cl; x[3] += at; x[4] += pu
    T[name] = c
P('■ 快適マジックインソール v3: 届いた相手（広告費の割合）と、同じ層の中の数字（Meta 計上）')
for name, _, _ in WK:
    c = T[name]; tot = [sum(c[g][i] for g in G) for i in range(5)]
    P(f"  {name}: 広告費 {tot[0]:,.0f}・クリック {tot[2]:.0f}（クリック率 {100*tot[2]/tot[1]:.2f}%・1人 {tot[0]/tot[2]:.0f}円）・カート÷クリック {100*tot[3]/tot[2]:.1f}%・購入 {tot[4]:.0f}（購入÷クリック {100*tot[4]/tot[2]:.2f}%）")
    P('     ' + '｜'.join(f"{g} 広告費 {100*c[g][0]/tot[0]:.0f}%・クリック率 {100*c[g][2]/c[g][1]:.2f}%・1人 {c[g][0]/c[g][2]:.0f}円・購入 {c[g][4]:.0f}/{c[g][2]:.0f}（{100*c[g][4]/c[g][2]:.1f}%）" for g in G))
# 顔ぶれの分と同じ層の中の分（2週目 → 4週目・購入÷クリック と クリック率）
def decomp(a, b, num, den):
    ca, cb = T[a], T[b]
    ta = sum(ca[g][num] for g in G) / sum(ca[g][den] for g in G); tb = sum(cb[g][num] for g in G) / sum(cb[g][den] for g in G)
    wb = {g: cb[g][den] / sum(cb[g][den] for g in G) for g in G}
    mixed = sum(wb[g] * ca[g][num] / ca[g][den] for g in G)      # b の顔ぶれ × a の層ごとの割合
    return ta, tb, mixed / ta, tb / mixed
for lab, num, den in (('クリック率', 2, 1), ('購入÷クリック', 4, 2), ('カート÷クリック', 3, 2)):
    for a, b in (('1週目 11/16〜22', '4週目 12/07〜11'), ('2週目 11/23〜29', '4週目 12/07〜11')):
        ta, tb, mix, within = decomp(a, b, num, den)
        P(f"  {lab} {a[:3]} → {b[:3]}: {100*ta:.2f}% → {100*tb:.2f}%（×{tb/ta:.2f}）＝ 顔ぶれの分 ×{mix:.2f} × 同じ層の中 ×{within:.2f}")
ple = lambda k, l: min(1.0, sum(math.exp(-l + x * math.log(l) - math.lgamma(x + 1)) for x in range(int(k) + 1)))
c1 = T['1週目 11/16〜22']; c2 = T['2週目 11/23〜29']; c4 = T['4週目 12/07〜11']
p12 = sum(c1[g][4] + c2[g][4] for g in G) / sum(c1[g][2] + c2[g][2] for g in G); k4 = sum(c4[g][4] for g in G); n4 = sum(c4[g][2] for g in G)
P(f"  4週目の Meta の購入 {k4:.0f}件: 1〜2週目の購入÷クリック（{100*p12:.2f}%）なら {p12*n4:.1f}件 → {k4:.0f}件以下は {ple(k4, p12*n4):.1%}")
# 新しく届いた人
R = json.load(open('meta_reach_cum_1116_raw.json'))['data']
cum = {}
for end, txt in R.items():
    for l in txt.splitlines()[1:]:
        p = l.strip().split(',')
        if p[0].startswith('快適マジックインソール'): cum[end] = (float(p[1]), float(p[2]))
P('■ 新しく届いた人（11/16 からの累計の到達の差・Meta の見積もり）')
prev = (0.0, 0.0)
for name, _, b in WK:
    r, i = cum[b]; nr = r - prev[0]; ni = i - prev[1]
    P(f"  {name}: 表示 {ni:,.0f}・新しく届いた人 {nr:,.0f}（1,000回見せて {1000*nr/ni:.0f}人）・累計 {r:,.0f}人・1人あたり {i/r:.2f}回")
    prev = (r, i)
# 印つきの来訪 → 購入（Shopify）と新しく届いた人を並べる
F = json.load(open('../nail_insole/shop_funnel_nail_insole_raw.json'))['data']['i']['tableData']['rows']
P('■ 印つきの来訪あたり購入（Shopify）: ' + '・'.join(f"{name[:3]} {100*sum(int(r['sessions_that_completed_checkout']) for r in F if a <= r['day'][:10] <= b)/sum(int(r['sessions']) for r in F if a <= r['day'][:10] <= b):.2f}%" for name, a, b in WK))
# 商品の状態・在庫・色
PR = json.load(open('shop_products_insole_nail_raw.json'))['data']
ins = PR['ins']['nodes'][0]; col = collections.defaultdict(lambda: [0, 0])
for v in ins['variants']['nodes']:
    c = v['title'].split(' / ')[0]; col[c][0] += 1; col[c][1] += 1 if v['availableForSale'] else 0
P(f"■ 商品（12/12 15時台の直読）: 快適マジックインソール {ins['status']}・値段 {sorted(set(v['price'] for v in ins['variants']['nodes']))}・色ごとの買えるサイズ " + '・'.join(f"{c} {a[1]}/{a[0]}" for c, a in col.items()))
V = json.load(open('shop_insole_variant_week_raw.json'))['data']['v']['tableData']['rows']
wk = collections.defaultdict(collections.Counter)
for r in V: wk[r['week'][:10]][r['product_variant_title'].split(' / ')[0]] += int(r['net_items_sold'])
P('  週ごとの色別の個数（月曜始まり）: ' + '｜'.join(f"{w[5:]} " + '・'.join(f"{c}{n}" for c, n in sorted(cc.items())) for w, cc in sorted(wk.items())))
P('  グリーンは 10/26 の週から1個も売れていない＝前から売り切れで、最近の変化ではない')
na = PR['nail']; P(f"  ナノガラス爪やすり {na['status']}・" + '・'.join(f"{v['title']} {'買える' if v['availableForSale'] else '売り切れ'}（在庫 {v['inventoryQuantity']}）" for v in na['variants']['nodes']))
# 旧キャンペーンの最後と v3 の最初（同じ動画・新しいキャンペーンにしただけで何が変わったか）
D = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['campaign'].startswith('快適マジックインソール'):
        c = D[(r['campaign'], r['date'])]
        for k in ('cost', 'imp', 'link_clicks', 'video_3s'): c[k] += float(r[k] or 0)
def span(camp, a, b):
    c = collections.Counter()
    for (cp, d), v in D.items():
        if cp == camp and a <= d <= b: c.update(v)
    return c
camps = sorted(set(k[0] for k in D)); P('■ インソールのキャンペーン: ' + '・'.join(f"{c}（{min(d for (cp, d) in D if cp == c)[5:]}〜{max(d for (cp, d) in D if cp == c)[5:]}）" for c in camps))
old = [c for c in camps if c != '快適マジックインソール v3']
for c in old:
    last = max(d for (cp, d) in D if cp == c); import datetime
    a = (datetime.date.fromisoformat(last) - datetime.timedelta(days=13)).isoformat(); s = span(c, a, last)
    if s['link_clicks'] > 50: P(f"  {c} の最後の14日（{a[5:]}〜{last[5:]}）: 広告費 {s['cost']:,.0f}・クリック率 {100*s['link_clicks']/s['imp']:.2f}%・1人 {s['cost']/s['link_clicks']:.0f}円・見せる値段 {1000*s['cost']/s['imp']:,.0f}円")
open('insole_why_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
