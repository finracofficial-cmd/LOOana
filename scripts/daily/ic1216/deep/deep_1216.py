# -*- coding: utf-8 -*-
"""12/16 18時台 ユーザー「もっと徹底的に分析して。原因をとにかく深掘りして」
① 13〜17時台の落ち込みは、過去の全部の5時間の窓と比べてどれくらい珍しいか（悪い時間を後から選んだ分を数える）
② 12時台（直前の1時間）を足すとどうなるか
③ Meta 側（ページに着いた数・カート・購入）で同じ形か＝ページは開いていたか
④ 来た人の様子（すぐ帰った割合・滞在時間・見たページ数）
⑤ 届いた相手（年代×性別・配置）は今日だけ違ったか
数字は保存したクエリ結果から読む（../h17/shop_dayhour_1125_1216_raw.json・meta_hourly_events・meta_age・meta_placement・shop_engage）。"""
import json, math, collections, statistics as st, csv, io
def pcdf(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(int(k) + 1))
sh = json.load(open('../h17/shop_dayhour_1125_1216_raw.json'))['data']
S = collections.defaultdict(lambda: [0, 0, 0, 0]); O = collections.defaultdict(int)
for r in sh['s']['tableData']['rows']:
    a = S[(r['day'], int(r['hour_of_day']))]
    for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): a[i] += int(r[k])
for r in sh['o']['tableData']['rows']: O[(r['day'], int(r['hour_of_day']))] += int(r['orders'])
days = sorted({d for d, h in S})
base = [d for d in days if '2026-11-25' <= d <= '2026-12-15' and d != '2026-12-14']
p_cart = sum(S[(d, h)][1] for d in base for h in range(24)) / sum(S[(d, h)][0] for d in base for h in range(24))
p_ord = sum(O[(d, h)] for d in base for h in range(24)) / sum(S[(d, h)][0] for d in base for h in range(24))
out = []
def win(d, s, n=5):
    hs = range(s, s + n)
    N = sum(S[(d, h)][0] for h in hs); C = sum(S[(d, h)][1] for h in hs); K = sum(O[(d, h)] for h in hs)
    return N, C, K
N, C, K = win('2026-12-16', 13)
pt_c, pt_o = pcdf(C, N * p_cart), pcdf(K, N * p_ord)
out.append(f"■ ① 今日の13〜17時台: 来訪 {N}・カート {C}（ふだんの割合 {p_cart:.2%} なら {N*p_cart:.1f}・この数以下 {pt_c:.2%}）・注文 {K}（{p_ord:.2%} なら {N*p_ord:.1f}・{pt_o:.2%}）")
out.append("  過去20日（11/25〜12/15・障害の12/14 を除く）の全部の5時間の窓（来訪150以上）で、同じくらい低い窓があった日:")
hit_c = collections.OrderedDict(); hit_o = collections.OrderedDict(); nwin = 0
for d in base:
    for s in range(0, 20):
        n, c, k = win(d, s)
        if n < 150: continue
        nwin += 1
        pc, po = pcdf(c, n * p_cart), pcdf(k, n * p_ord)
        if pc <= pt_c: hit_c.setdefault(d, []).append((s, n, c, round(pc * 100, 2)))
        if po <= pt_o: hit_o.setdefault(d, []).append((s, n, k, round(po * 100, 2)))
out.append(f"  窓の数 {nwin}・カートが今日以下の珍しさだった日 {len(hit_c)}/{len(base)}日・注文が今日以下の珍しさだった日 {len(hit_o)}/{len(base)}日")
for d, v in hit_c.items():
    b = min(v, key=lambda x: x[3]); out.append(f"   カート {d[5:]} {b[0]}〜{b[0]+4}時台: 来訪 {b[1]}・カート {b[2]}（{b[3]}%）")
for d, v in hit_o.items():
    b = min(v, key=lambda x: x[3]); out.append(f"   注文 {d[5:]} {b[0]}〜{b[0]+4}時台: 来訪 {b[1]}・注文 {b[2]}（{b[3]}%）")
# 逆に「飛び抜けて良い1時間」
out.append("\n■ ② 直前の12時台を足す")
n12, c12, k12 = S[('2026-12-16', 12)][0], S[('2026-12-16', 12)][1], O[('2026-12-16', 12)]
v12 = sorted(O[(d, 12)] for d in base); vc12 = sorted(S[(d, 12)][1] / S[(d, 12)][0] for d in base)
out.append(f"  12時台: 来訪 {n12}・カート {c12}（{c12/n12:.1%}）・注文 {k12}｜過去20日の12時台の注文 {v12[0]}〜{v12[-1]}・真ん中 {st.median(v12):.0f}・カートの割合 {vc12[0]:.1%}〜{vc12[-1]:.1%}")
N6, C6, K6 = win('2026-12-16', 12, 6)
out.append(f"  12〜17時台: 来訪 {N6}・カート {C6}（見込み {N6*p_cart:.1f}・この数以下 {pcdf(C6, N6*p_cart):.1%}）・注文 {K6}（見込み {N6*p_ord:.1f}・この数以下 {pcdf(K6, N6*p_ord):.1%}）")
past6 = [win(d, 12, 6) for d in base]
out.append(f"  過去20日の12〜17時台: カートの割合 {min(c/n for n,c,k in past6):.1%}〜{max(c/n for n,c,k in past6):.1%}（今日 {C6/N6:.1%}・今日より低い日 {sum(1 for n,c,k in past6 if c/n < C6/N6)}/20）・来訪あたり注文 {min(k/n for n,c,k in past6):.2%}〜{max(k/n for n,c,k in past6):.2%}（今日 {K6/N6:.2%}・今日より低い日 {sum(1 for n,c,k in past6 if k/n < K6/N6)}/20）")
N18, C18, K18 = win('2026-12-16', 0, 18)
past18 = [win(d, 0, 18) for d in base]
out.append(f"  0〜17時台: カートの割合 今日 {C18/N18:.2%}（今日より低い日 {sum(1 for n,c,k in past18 if c/n < C18/N18)}/20）・来訪あたり注文 {K18/N18:.2%}（{sum(1 for n,c,k in past18 if k/n < K18/N18)}/20）・注文 {K18}件（来訪 {N18} × {p_ord:.2%} ＝ {N18*p_ord:.1f}・この数以下 {pcdf(K18, N18*p_ord):.0%}）")

# ③ Meta 側
M = collections.defaultdict(lambda: [0.0] * 7)
for line in json.load(open('meta_hourly_events_1125_1216_raw.json'))['data']['data'].splitlines()[1:]:
    p = [x.strip().strip('"') for x in line.strip().split(',')]
    f = lambda x: 0.0 if x in ('null', '') else float(x)
    a = M[(p[0], int(p[1][:2]))]
    for i in range(7): a[i] += f(p[2 + i])
def magg(d, hs):
    v = [sum(M[(d, h)][i] for h in hs) for i in range(7)]
    return dict(cost=v[0], imp=v[1], clk=v[2], lpv=v[3], atc=v[4], ic=v[5], pur=v[6])
out.append("\n■ ③ Meta が数えた数（13〜16時台＝数字が出そろった4時間・17時台は取り込み途中なので除く）")
hs = range(13, 17); t = magg('2026-12-16', hs); P = [magg(d, hs) for d in base]
for lab, f, fmt in (('ページに着いた数÷クリック', lambda r: r['lpv'] / r['clk'], '{:.2f}'), ('カート÷クリック', lambda r: r['atc'] / r['clk'], '{:.1%}'),
                    ('決済開始÷クリック', lambda r: r['ic'] / r['clk'], '{:.1%}'), ('購入÷クリック', lambda r: r['pur'] / r['clk'], '{:.1%}'),
                    ('クリック率', lambda r: r['clk'] / r['imp'], '{:.2%}'), ('1,000回見せる値段', lambda r: r['cost'] / r['imp'] * 1000, '{:,.0f}円'), ('1人呼ぶ値段', lambda r: r['cost'] / r['clk'], '{:.0f}円')):
    v = sorted(f(r) for r in P)
    out.append(f"  {lab}: 今日 {fmt.format(f(t))}｜過去20日 {fmt.format(v[0])}〜{fmt.format(v[-1])}・真ん中 {fmt.format(st.median(v))}・今日より低い日 {sum(1 for x in v if x < f(t))}/20")
t12 = magg('2026-12-16', [12]); P12 = [magg(d, [12]) for d in base]
v = sorted(r['atc'] / r['clk'] for r in P12)
out.append(f"  12時台だけ: クリック {t12['clk']:.0f}・カート {t12['atc']:.0f}（{t12['atc']/t12['clk']:.0%}｜過去20日 {v[0]:.0%}〜{v[-1]:.0%}）・購入 {t12['pur']:.0f}")
t6 = magg('2026-12-16', range(12, 17)); P6 = [magg(d, range(12, 17)) for d in base]
v = sorted(r['atc'] / r['clk'] for r in P6); vp = sorted(r['pur'] / r['clk'] for r in P6)
out.append(f"  12〜16時台: カート÷クリック 今日 {t6['atc']/t6['clk']:.1%}（過去20日 {v[0]:.1%}〜{v[-1]:.1%}・真ん中 {st.median(v):.1%}・今日より低い日 {sum(1 for x in v if x < t6['atc']/t6['clk'])}/20）・購入÷クリック {t6['pur']/t6['clk']:.1%}（{vp[0]:.1%}〜{vp[-1]:.1%}・真ん中 {st.median(vp):.1%}・{sum(1 for x in vp if x < t6['pur']/t6['clk'])}/20）")

# ④ 来た人の様子
eg = json.load(open('shop_engage_raw.json'))['data']
out.append("\n■ ④ 広告から来た人の様子（13〜17時台・12/02〜12/16）: すぐ帰った割合｜平均の滞在｜1来訪で見たページ数｜カートの割合")
rows = eg['ig']['tableData']['rows']
vals = []
for r in rows:
    s_ = int(r['sessions']); b = float(r['bounce_rate']); du = float(r['average_session_duration']); pv = int(r['pageviews']) / s_; c = int(r['sessions_with_cart_additions']) / s_
    vals.append((r['day'], s_, b, du, pv, c))
past = [v for v in vals if v[0] not in ('2026-12-16', '2026-12-14')]
for v in vals:
    if v[0] >= '2026-12-09': out.append(f"  {v[0][5:]}: 来訪 {v[1]:>3}・{v[2]:.1%}｜{v[3]:>5.1f}秒｜{v[4]:.2f}｜{v[5]:.1%}" + ('（Meta の障害の日）' if v[0] == '2026-12-14' else ''))
t = vals[-1]
for i, lab, fmt in ((2, 'すぐ帰った割合', '{:.1%}'), (3, '平均の滞在', '{:.1f}秒'), (4, '見たページ数', '{:.2f}')):
    x = sorted(p[i] for p in past)
    out.append(f"  {lab}: 今日 {fmt.format(t[i])}｜過去13日 {fmt.format(x[0])}〜{fmt.format(x[-1])}・真ん中 {fmt.format(st.median(x))}・今日より低い日 {sum(1 for y in x if y < t[i])}/13")
out.append("  今日の時間ごと（全部の来訪）: " + ' '.join(f"{r['hour_of_day']}時 {float(r['bounce_rate']):.0%}/{float(r['average_session_duration']):.0f}秒" for r in eg['hh']['tableData']['rows'] if 9 <= int(r['hour_of_day']) <= 17))

# ⑤ 届いた相手
def table(fn, keyf):
    T = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
    for row in csv.reader(io.StringIO('\n'.join(l.strip() for l in json.load(open(fn))['data']['data'].splitlines()[1:]))):
        f = lambda x: 0.0 if x in ('null', '') else float(x)
        k = keyf(row)
        if k is None: continue
        a = T[row[0]][k]; a[0] += f(row[3]); a[1] += f(row[5]); a[2] += f(row[6])
    return T
A = table('meta_age_1209_1216_raw.json', lambda r: None if r[2] == 'unknown' or r[1] == 'Unknown' else (('45歳以上' if r[1] in ('45-54', '55-64', '65+') else '44歳以下') + ('・女性' if r[2] == 'female' else '・男性')))
out.append("\n■ ⑤ 届いた相手（広告費の割合・1日ぶん。時間ごとには分けられない）")
ks = ['44歳以下・女性', '44歳以下・男性', '45歳以上・女性', '45歳以上・男性']
for d in sorted(A):
    tot = sum(A[d][k][0] for k in ks)
    out.append(f"  {d[5:]}: " + '｜'.join(f"{k} {A[d][k][0]/tot:.0%}" for k in ks) + ('（障害の日）' if d == '2026-12-14' else '') + ('（18時台まで）' if d == '2026-12-16' else ''))
Pl = table('meta_placement_1209_1216_raw.json', lambda r: {'feed': 'Instagram フィード' if r[1] == 'instagram' else 'Facebook フィード', 'instagram_reels': 'Instagram リール', 'instagram_stories': 'Instagram ストーリーズ', 'facebook_reels': 'Facebook リール', 'threads_feed': 'Threads'}.get(r[2], 'その他'))
pk = ['Instagram フィード', 'Instagram リール', 'Instagram ストーリーズ', 'Facebook フィード', 'Facebook リール', 'Threads']
for d in sorted(Pl):
    tot = sum(v[0] for v in Pl[d].values())
    out.append(f"  {d[5:]}: " + '｜'.join(f"{k.replace('Instagram ','IG ').replace('Facebook ','FB ')} {Pl[d][k][0]/tot:.0%}" for k in pk))
open('deep_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
