# -*- coding: utf-8 -*-
"""12/25 09時台 ユーザー「ガラスクリーナーどうしよう？何がこんな悪くなった要因だ？？ ナノガラスもcvrは変わってないから動画変更意味ない？でも冬テストのcvrたかくない？ センサーライトは売れてるよ」
①伸縮ガラスクリーナー: 期間ごとに 広告費/日・1,000回見せる値段・1,000回で押す人・1人呼ぶ値段・押した100人の注文（Shopify の商品の全注文は日別に無いので個数）・来た1人から残る粗利・倍率・利益/日
②広告1本ずつ（12/14〜12/24）③ナノガラス脱毛パッド: 2つの広告の CVR と倍率④クリップ式ソーラーセンサーライトの出してからの倍率"""
import csv, json, collections, datetime, math
out = []; p = out.append
D = datetime.date; rng = lambda a, b: [(a + datetime.timedelta(i)).isoformat() for i in range((b - a).days + 1)]
V = collections.defaultdict(lambda: [0.0] * 4); S = collections.defaultdict(lambda: [0.0, 0.0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    for i, k in enumerate(('cost', 'imp', 'link_clicks', 'video_3s')): V[(r['campaign'], r['ad_id'], r['date'])][i] += float(r[k] or 0)
for r in csv.DictReader(open('data/daily/daily_sales.csv', encoding='utf-8')):
    S[(r['name'], r['date'])][0] += float(r['gross']); S[(r['name'], r['date'])][1] += abs(float(r['disc'] or 0))
def per(prod, camp, C, P, ds):
    v = [sum(x[i] for (c, a, d), x in V.items() if c == camp and d in ds) for i in range(4)]
    g = sum(S[(prod, d)][0] for d in ds); dc = sum(S[(prod, d)][1] for d in ds); n = g / P; gp = g - dc - n * C; k = len(ds)
    return v, n, gp, k
G = ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', 988, 3980)
p('■ ①伸縮ガラスクリーナー（商品の全部の個数・広告費は自分のキャンペーンだけ）')
B = None
for lab, a, b in (('9/07〜10/04', D(2026,9,7), D(2026,10,4)), ('10/05〜11/01', D(2026,10,5), D(2026,11,1)), ('11/02〜11/22', D(2026,11,2), D(2026,11,22)), ('11/23〜12/07', D(2026,11,23), D(2026,12,7)), ('12/08〜12/20', D(2026,12,8), D(2026,12,20)), ('12/21〜12/24', D(2026,12,21), D(2026,12,24))):
    v, n, gp, k = per(*G, rng(a, b)); c, im, cl, v3 = v
    cpm, ctr, cpv, cvr, gpv = c / im * 1000, cl / im * 1000, c / cl, n / cl * 100, gp / cl
    p(f"  {lab}: 広告費/日 {c/k:,.0f}｜1,000回見せる値段 {cpm:,.0f}円｜1,000回で押す人 {ctr:.1f}｜1人呼ぶ値段 {cpv:.0f}円｜3秒まで見た {v3/im:.1%}・見た人が押す {cl/v3:.1%}｜押した100人の個数 {cvr:.2f}｜来た1人から残る粗利 {gpv:.0f}円｜倍率 {gp/c:.2f}｜利益/日 {(gp-c)/k:+,.0f}｜{n/k:.1f}個/日")
    if lab.startswith('9/07'): B = (cpm, ctr, gpv, gp / c)
    else:
        x = [math.log(cpm / B[0]), -math.log(ctr / B[1]), -math.log(gpv / B[2])]; t = sum(x)
        p(f"      9月から: 見せる値段 ×{cpm/B[0]:.2f}・押す人 ×{ctr/B[1]:.2f}・来た1人から残る粗利 ×{gpv/B[2]:.2f} → 倍率 ×{(gp/c)/B[3]:.2f}（下がりの内訳 見せる値段 {x[0]/t:.0%}・押す人 {x[1]/t:.0%}・買う側 {x[2]/t:.0%}）")
p('■ ②同じ時期のほかの広告（伸縮ガラスクリーナーのキャンペーンを除く全部）')
for lab, a, b in (('9/07〜10/04', D(2026,9,7), D(2026,10,4)), ('11/02〜11/22', D(2026,11,2), D(2026,11,22)), ('12/08〜12/24', D(2026,12,8), D(2026,12,24))):
    ds = rng(a, b); v = [sum(x[i] for (c, _, d), x in V.items() if c != G[1] and d in ds) for i in range(4)]
    p(f"  {lab}: 1,000回見せる値段 {v[0]/v[1]*1000:,.0f}円・1,000回で押す人 {v[2]/v[1]*1000:.1f}・1人 {v[0]/v[2]:.0f}円")
L = json.load(open('scripts/daily/ic1225/h09/lp_ads_raw.json')); L = L.get('data', L)
W = collections.defaultdict(lambda: [0, 0, 0, 0])
for al in ('a', 'b'):
    for r in L[al]['tableData']['rows']:
        for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): W[(r['utm_content'], r['week'])][i] += int(r[k])
wk = ['2026-11-02', '2026-11-09', '2026-11-16', '2026-11-23', '2026-11-30', '2026-12-07', '2026-12-14', '2026-12-21']
p('■ ③来た人の買う割合（広告の印つきの来訪・週ごと・12/21 の週は 24日まで）')
def line(nm, ids):
    s = []
    for w in wk:
        x = [sum(W[(i, w)][j] for i in ids) for j in range(4)]
        if x[0] >= 15: s.append(f"{w[5:]} {x[3]/x[0]:.1%}（{x[0]}人{x[3]}件・カート {x[1]/x[0]:.1%}）")
    p(f"  {nm}: " + '｜'.join(s))
line('伸縮ガラスクリーナー 全部', sorted({i for i, w in W if i in ('52565416390412','52574893796212','52590122221812','52594630965612','52593676978812','52592442991012','52585522589612','52585522590812')}))
line('  主A', ['52565416390412']); line('  主C', ['52590122221812']); line('  sabu A', ['52574893796212']); line('  sabu 3', ['52593676978812']); line('  sabu B', ['52594630965612'])
line('ナノガラス脱毛パッド２ A', ['6982375685008']); line('ナノガラス脱毛パッド２冬テスト A', ['52591064841012'])
a = [sum(W[('52591064841012', w)][j] for w in wk) for j in range(4)]; b = [sum(W[('6982375685008', w)][j] for w in wk[4:]) for j in range(4)]
q = (a[3] + b[3]) / (a[0] + b[0]); z = (a[3] / a[0] - b[3] / b[0]) / math.sqrt(q * (1 - q) * (1 / a[0] + 1 / b[0]))
p(f"  冬テスト {a[3]}/{a[0]}＝{a[3]/a[0]:.2%} ↔ ２ {b[3]}/{b[0]}＝{b[3]/b[0]:.2%}（{a[3]/a[0]/(b[3]/b[0]):.1f}倍・z {z:+.1f}）")
p('■ ④伸縮ガラスクリーナーの広告1本ずつ（12/14〜12/24）')
M = [l.strip().split(',') for l in json.load(open('scripts/daily/ic1225/h09/meta_h09_raw.json'))['data']['data'].splitlines()[1:]]
N = {'52565416390412': '主A', '52590122221812': '主C', '52574893796212': 'sabu A', '52594630965612': 'sabu B', '52593676978812': 'sabu 3', '52594785222612': 'sabu C（今日から）'}
for i, nm in N.items():
    v = [sum(x[j] for (c, a_, d), x in V.items() if a_ == i and '2026-12-14' <= d) for j in range(4)]
    t = next((m for m in M if m[3].strip('"') == i), None); s = ''
    if t: tc, ti, tk, t3 = [float(x) if x != 'null' else 0 for x in t[4:8]]; s = f"｜今日（途中）{tc:,.0f}円・{tk:.0f}人・1人 {tc/tk if tk else 0:.0f}円・3秒 {t3/ti:.0%}・見た人が押す {tk/t3:.1%}"
    p(f"  {nm}: " + (f"広告費 {v[0]:,.0f}・{v[2]:.0f}人・1人 {v[0]/v[2]:.0f}円・1,000回 {v[0]/v[1]*1000:,.0f}円・押す人 {v[2]/v[1]*1000:.1f}・3秒 {v[3]/v[1]:.0%}・見た人が押す {v[2]/v[3]:.1%}" if v[2] else '12/24 まで配信なし') + s)
SH = json.load(open('scripts/daily/ic1225/h09/shop_h09_raw.json')); SH = SH.get('data', SH)
p('■ ⑤今日ここまで（途中）')
o = n = g = 0; clip = [0, 0, 0]; H = [0, 0, 0]
for r in SH['s']['tableData']['rows']:
    for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_completed_checkout')): H[i] += int(r[k])
pr = collections.defaultdict(lambda: [0, 0, 0])
for r in SH['p']['tableData']['rows']:
    t = r['product_title'] or ''
    if r['day'] != '2026-12-25' or not t or 'VIP' in t or '優先配送' in t: continue
    k = t.split('LOOTY')[-1].split('【')[0].strip(); net = int(r['gross_sales']) + int(float(r['discounts']))
    for i, x in enumerate((int(r['orders']), int(r['net_items_sold']), net)): pr[k][i] += x
cost = sum(float(m[4]) for m in M)
p(f"  来訪 {H[0]}・カート {H[1]}（{H[1]/H[0]:.1%}）・買った {H[2]}（{H[2]/H[0]:.2%}）｜売上 {sum(x[2] for x in pr.values()):,}・{sum(x[1] for x in pr.values())}個｜広告費 {cost:,.0f}")
for k, x in sorted(pr.items(), key=lambda z: -z[1][2]): p(f"    {k}: {x[0]}注文 {x[1]}個 {x[2]:,}円")
x = pr['クリップ式ソーラーセンサーライト']; c = 3472 + 3320; gp = x[2] - 1550 * x[1]
p(f"  クリップ式ソーラーセンサーライト 出してから（12/24 14:37〜）: 広告費 {c:,}・{x[0]}注文 {x[1]}個・売上 {x[2]:,}・粗利 {gp:,}・倍率 {gp/c:.2f}・利益 {gp-c:+,}｜今日 広告費 3,320・14人・1人 {3320/14:.0f}円")
open('scripts/daily/ic1225/h09/glass_nano_1225.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
