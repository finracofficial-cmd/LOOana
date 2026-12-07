# -*- coding: utf-8 -*-
"""12/08 00:3x ナノガラス爪やすり: 12/06 19時台からカート0 の中身（数字は取得ファイルから読む）"""
import json, math, collections
P = lambda f: json.load(open(f))
def pois_le(k, lam): return sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k + 1))
# Shopify（着いたページ＝爪やすりのページ）
S = P('shop_nail_sessions_raw.json')['data']
print('① Shopify 日ごと（来訪・カート・決済画面・購入）')
for r in S['d']['tableData']['rows']: print(' ', r['day'], r['sessions'], r['sessions_with_cart_additions'], r['sessions_that_reached_checkout'], r['sessions_that_completed_checkout'])
H = S['h']['tableData']['rows']
jst = lambda z: (int(z[8:10]) + (1 if int(z[11:13]) + 9 >= 24 else 0), (int(z[11:13]) + 9) % 24)
pre = [r for r in H if jst(r['hour']) == (6,) + () or False]
b_s = b_c = a_s = a_c = 0
for r in H:
    d, h = jst(r['hour']); s, c = int(r['sessions']), int(r['sessions_with_cart_additions'])
    if (d, h) < (6, 19): b_s += s; b_c += c
    else: a_s += s; a_c += c
print(f'② 12/06 0〜18時台: 来訪 {b_s}・カート {b_c}／12/06 19時〜12/08 00時台: 来訪 {a_s}・カート {a_c}')
last = [r['hour'] for r in H if int(r['sessions_with_cart_additions'])][-1]; print('   最後にカートが出た時間（日本時間）', jst(last))
D = {r['day']: r for r in S['d']['tableData']['rows']}
bs = sum(int(D[d]['sessions']) for d in D if '2026-11-29' <= d <= '2026-12-05'); bc = sum(int(D[d]['sessions_with_cart_additions']) for d in D if '2026-11-29' <= d <= '2026-12-05')
rate = bc / bs; lam = rate * a_s
print(f'   11/29〜12/05 のカート率 {bc}/{bs}={rate:.1%} → 12/06 19時からの {a_s} 来訪の見込み {lam:.1f}・0 の確率 {math.exp(-lam):.2%}')
# Meta 年代×性別
rows = P('meta_nail_agegender_1201_1207_raw.json')['data']['data'][1:]
band = lambda a: '45歳以上' if a in ('45-54', '55-64', '65+') else ('44歳以下' if a != 'Unknown' else None)
agg = collections.defaultdict(lambda: [0, 0, 0, 0])
for d, a, g, cost, imp, clk, lpv, atc in rows:
    b = band(a)
    if not b: continue
    x = agg[(d, b)]; x[0] += cost or 0; x[1] += clk or 0; x[2] += lpv or 0; x[3] += atc or 0
print('③ Meta 年代別（広告費・クリック・Meta のカート）と 広告費の45歳以上の割合')
for d in sorted({k[0] for k in agg}):
    o, y = agg[(d, '45歳以上')], agg[(d, '44歳以下')]
    print(f'  {d} 45歳以上 {o[0]:>6,}円 {o[1]:>3}クリック カート{o[3]}｜44歳以下 {y[0]:>6,}円 {y[1]:>3}クリック カート{y[3]}｜45歳以上の割合 広告費 {o[0]/(o[0]+y[0]):.0%}・クリック {o[1]/max(1,o[1]+y[1]):.0%}')
base = {b: [sum(agg[(d, b)][i] for d in ('2026-12-01','2026-12-02','2026-12-03','2026-12-04','2026-12-05')) for i in range(4)] for b in ('45歳以上', '44歳以下')}
cr = {b: base[b][3] / base[b][1] for b in base}
print('   12/01〜05 のクリックあたりカート（Meta）', {b: f'{base[b][3]}/{base[b][1]}={cr[b]:.1%}' for b in base})
for d in ('2026-12-06', '2026-12-07'):
    exp = sum(agg[(d, b)][1] * cr[b] for b in cr); same = (agg[(d,'45歳以上')][1] + agg[(d,'44歳以下')][1]) * sum(base[b][3] for b in base) / sum(base[b][1] for b in base)
    got = sum(agg[(d, b)][3] for b in cr)
    print(f'   {d}: カート 実際 {got}・年代の割合をそのまま当てた見込み {exp:.1f}（その数以下 {pois_le(got, exp):.1%}）・年代を分けない見込み {same:.1f}（{pois_le(got, same):.1%}）')
# 配置
rows = P('meta_nail_placement_1201_1207_raw.json')['data']['data'][1:]
pg = collections.defaultdict(lambda: [0, 0, 0])
for d, pub, pos, cost, imp, clk, lpv, atc in rows:
    k = 'IGリール' if pos == 'instagram_reels' else ('IGフィード' if (pub, pos) == ('instagram', 'feed') else 'ほか')
    per = '12/01〜05' if d <= '2026-12-05' else d[5:]
    x = pg[(per, k)]; x[0] += cost or 0; x[1] += clk or 0; x[2] += atc or 0
print('④ 配置（広告費・クリック・カート）')
for per in ('12/01〜05', '12-06', '12-07'):
    tot = sum(pg[(per, k)][0] for k in ('IGリール', 'IGフィード', 'ほか'))
    print(' ', per, '｜'.join(f"{k} {pg[(per,k)][0]/tot:.0%}・{pg[(per,k)][1]}クリック・カート{pg[(per,k)][2]}" for k in ('IGフィード', 'IGリール', 'ほか')))
# ⑤ 最後の注文と「商品の更新」の時刻・最後の注文からの広告費
O = P('shop_orders_1206_raw.json')['data']['orders']['nodes']
last = [o for o in O if any('爪やすり' in l['title'] for l in o['lineItems']['nodes'])][-1]
pr = P('shop_nail_product_raw.json')['data']['product']
print(f"⑤ 爪やすりの最後の注文 {last['name']} {last['createdAt']}（UTC）／商品・ブラックの更新 {pr['updatedAt']}・{pr['variants']['nodes'][0]['updatedAt']}（UTC）")
Hh = P('meta_nail_hourly_1206_1208_raw.json')['data']['data'][1:]
aft = [r for r in Hh if (r[0], r[1][:2]) >= ('2026-12-06', '19')]
c = sum(r[2] or 0 for r in aft); k = sum(r[3] or 0 for r in aft); a = sum(r[4] or 0 for r in aft); pu = sum(r[5] or 0 for r in aft)
d7 = sum(r[2] or 0 for r in Hh if r[0] == '2026-12-07')
print(f'   12/06 19時〜12/08 00時台の広告費 {c:,}円・{k}クリック・Meta のカート {a}・購入 {pu}（12/07 だけで {d7:,}円）')
print(f'   事故停止の線（売価−原価）×3 = (3980−710)×3 = {(3980-710)*3:,}円（基準6 は出してから購入0のときの線）')
# ⑥ 45歳以上だけ・ブラウザ別
o7 = agg[('2026-12-07', '45歳以上')]; e = o7[1] * cr['45歳以上']
print(f'⑥ 12/07 の45歳以上だけ: {o7[1]}クリック・カート {o7[3]}（12/01〜05 の割合なら見込み {e:.1f}・0 の確率 {math.exp(-e):.1%}）')
B = P('shop_nail_browser_raw.json')['data']
for k, lab in (('b', '11/29〜12/05'), ('a', '12/06〜12/08')):
    rows = B[k]['tableData']['rows']; top = [r for r in rows if r['session_device_browser'] in ('Instagram', 'Facebook') and r['referrer_source'] == 'social']
    rest_s = sum(int(r['sessions']) for r in rows if r not in top); rest_c = sum(int(r['sessions_with_cart_additions']) for r in rows if r not in top)
    print('  ', lab, '｜'.join(f"{r['session_device_browser']}のアプリ内 {r['sessions']}来訪・カート{r['sessions_with_cart_additions']}" for r in top), f'｜ほか {rest_s}来訪・カート{rest_c}')
