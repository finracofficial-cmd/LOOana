# -*- coding: utf-8 -*-
"""12/22 昼 ①12/21 に動かした予算の結果を円で置く ②「買う割合・1人呼ぶ値段・1注文の粗利・広告費」がそれぞれ1割よくなったときの利益 を計算する（どれも計算上の目安。予測ではない）。
使うもの: /tmp/rep1221w.pkl（12/22 朝の定例の集計）・12/21 の広告費の取り直し（meta_ad_1220_1222_raw.json）・来訪と購入（shop_prod_day_raw.json・shop_lp_raw.json）。"""
import pickle, json, csv, collections
d = pickle.load(open('/tmp/rep1221w.pkl', 'rb'))
f = lambda x: 0 if x in ('null', '') else float(x)
AS = collections.defaultdict(lambda: collections.defaultdict(float)); T = collections.defaultdict(float)
for r in csv.reader([l.strip() for l in json.load(open('meta_ad_1220_1222_raw.json'))['data']['data'].splitlines()[1:]]):
    day, camp, adset, ad, aid, cost, imp, clk, v3, atc, pur = r
    AS[day][adset] += f(cost); T[day] += f(cost)
out = []; O = out.append
# ---- ① 店の7日の土台 ----
extra = T['2026-12-21'] - d['ACCT1']
S7, K7, A7 = sum(d['N7'].values()), sum(d['K7'].values()), d['ACCT7'] + extra
gp7 = S7 - K7; pr7 = gp7 - A7; day = lambda x: x / 7
O(f"■ 7日（12/15〜21）の土台: 売上 {day(S7):,.0f}・粗利 {day(gp7):,.0f}・広告費 {day(A7):,.0f}・利益 {day(pr7):,.0f}円/日（倍率 {gp7/A7:.3f}・粗利率 {gp7/S7:.1%}）")
assert abs(day(pr7) - 56176) < 5
O('■ それぞれが1割よくなったときの利益の増え方（ほかは同じと置いた計算）')
O(f"  来た人の買う割合 +1割（広告費は同じ）: 粗利 +1割 ＝ {day(gp7)*0.1:+,.0f}円/日")
O(f"  1注文の粗利（まとめ買い・値段）+1割: {day(gp7)*0.1:+,.0f}円/日（割引を増やさずに上がった場合）")
O(f"  1人呼ぶ値段 −1割（広告費は同じ・来る人が 1/0.9 倍）: {day(gp7)*(1/0.9-1):+,.0f}円/日")
O(f"  広告費だけ +1割（倍率が同じまま）: {day(pr7)*0.1:+,.0f}円/日")
ss = json.load(open('shop_prod_day_raw.json'))['data']
keys = {k: [c['name'] for c in v['tableData']['columns']] for k, v in ss.items() if isinstance(v, dict) and v.get('tableData')}
fun = [k for k, c in keys.items() if 'sessions' in c][0]
F = [r for r in ss[fun]['tableData']['rows'] if '2026-12-15' <= r['day'] <= '2026-12-21']
v = sum(int(r['sessions']) for r in F); p = sum(int(r['sessions_that_completed_checkout']) for r in F); c = sum(int(r['sessions_with_cart_additions']) for r in F)
O(f"  来訪 {v/7:,.0f}/日・カート {c/v:.2%}・購入 {p/v:.2%} → 買う割合が +0.1ポイント ＝ {v/7*0.001:.1f}件/日 ＝ {v/7*0.001*gp7/ (p):+,.0f}円/日（1件の粗利 {gp7/p:,.0f}円）")
# ---- ② 着いたページごと: 買う割合が低い4ページが店の真ん中になったら ----
LP = json.load(open('shop_lp_raw.json'))['data']
O('■ 買う割合がページで違う（12/08〜21・来訪200以上）')
rows = [r for r in LP['a']['tableData']['rows'] if int(r['sessions']) >= 200 and '/products/' in (r.get('landing_page_path') or '')]
rows.sort(key=lambda r: -int(r['sessions'])); tv = sum(int(r['sessions']) for r in rows); tp = sum(int(r['sessions_that_completed_checkout']) for r in rows)
for r in rows[:14]:
    s_, c_, k_, p_ = (int(r[x]) for x in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'))
    O(f"  {r['landing_page_path'][10:62]}｜来訪 {s_}・カート {c_/s_:.1%}・決済画面→購入 {p_/k_ if k_ else 0:.0%}・来た100人 {p_/s_*100:.1f}件")
O(f"  この {len(rows)}ページの合計 来訪 {tv}・来た100人 {tp/tv*100:.2f}件")
low = rows[:1] + [r for r in rows[1:] if int(r['sessions']) > 2000 and int(r['sessions_that_completed_checkout']) / int(r['sessions']) < 0.029]
lv = sum(int(r['sessions']) for r in low); lp = sum(int(r['sessions_that_completed_checkout']) for r in low)
O(f"  来訪が多くて買う割合が低いページ（{len(low)}ページ）: 来訪 {lv/14:,.0f}/日・来た100人 {lp/lv*100:.2f}件 → 3.0件になれば {(0.03*lv-lp)/14:+.1f}件/日 ＝ 粗利 {(0.03*lv-lp)/14*gp7/p:+,.0f}円/日")
# ---- ③ 12/21 に動かした予算の結果 ----
O('■ 12/21 の 00:16〜00:28 に動かした予算の結果（12/21 の広告費 − 12/20 の広告費 × その商品の 12/21 の倍率−1。計算上の目安）')
ck = {'2026-12-20': AS['2026-12-20'], '2026-12-21': AS['2026-12-21']}
M = {}
for n in d['N1']: M[n] = (d['N1'][n] - d['K1'].get(n, 0)) / d['A1'][n] if d['A1'].get(n) else None
CH = [('ナノガラス脱毛パッド２', 21000, 18000, 'ナノガラス脱毛パッド'), ('ナノガラス脱毛パッド２冬テスト', 8000, 6500, 'ナノガラス脱毛パッド'), ('スマートノーズEMS美顔器', 13000, 11000, 'スマートノーズEMS美顔器'), ('油膜除去', 10000, 8000, '油膜除去＆撥水ガラスクリーナー'), ('伸縮ガラスクリーナー', 11000, 8000, '伸縮ガラスクリーナー'), ('ソーラー', 10000, 12000, 'ソーラー充電式トランクセンサーライト'), ('クリアビュー', 5500, 8000, 'クリアビューレインガードフィルム'), ('カタログ', 13000, 15000, None)]
tot = 0
for key, b0, b1, prod in CH:
    hit = [k for k in AS['2026-12-21'] if (k == key if key in ('ナノガラス脱毛パッド２', 'ナノガラス脱毛パッド２冬テスト', '伸縮ガラスクリーナー') else key in k)]
    c0 = sum(AS['2026-12-20'].get(k, 0) for k in hit); c1 = sum(AS['2026-12-21'].get(k, 0) for k in hit)
    m = M.get(prod) if prod else (28273 - 7350) / AS['2026-12-21'][hit[0]]
    e = (b1 - b0) * (m - 1) if m else 0; tot += e
    O(f"  {hit} {b0:,} → {b1:,}円: 広告費 12/20 {c0:,.0f} → 12/21 {c1:,.0f}・12/21 の倍率 {m:.2f} → 動かした {b1-b0:+,}円分の利益 {e:+,.0f}円")
O(f"  合計 {tot:+,.0f}円（昨日の利益の前の6日との差 {pr7/7*0+ (d['ACCT1']*0):.0f}…下に別に書く）")
S1, K1, A1 = sum(d['N1'].values()), sum(d['K1'].values()), T['2026-12-21']
pr1 = S1 - K1 - A1; pr6 = (pr7 - pr1) / 6
O(f"  12/21 の利益 {pr1:,.0f} ↔ その前の6日（12/15〜20）の平均 {pr6:,.0f}円/日＝差 {pr1-pr6:+,.0f}円。予算の変更の分は {tot:+,.0f}円")
out = [x for x in out if '…下に別に書く' not in x]
open('levers_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
