# -*- coding: utf-8 -*-
"""12/25 15時台 ユーザー「ドアポケットは停止かな？、スマートはなんで急に売れなくなったん？」 日ごと: 売上・広告・押す割合（12/25 は 15:23 まで）"""
import csv, collections, pickle
C = pickle.load(open('/tmp/rep1224w.pkl', 'rb'))['COST']
NM = {'高見えレザードアポケット': ('高見えレザードアポケットv2',), 'スマートノーズEMS美顔器': ('スマートノーズEMS美顔器v2', 'スマートノーズEMS美顔器 v2')}
P = {'高見えレザードアポケット': 3980, 'スマートノーズEMS美顔器': 6980}
S = collections.defaultdict(lambda: [0, 0])
for r in csv.DictReader(open('data/daily/daily_sales.csv')):
    for n in NM:
        if r['name'].strip() == n: S[n, r['date']][0] += float(r['gross']); S[n, r['date']][1] += float(r['disc'])
A = collections.defaultdict(lambda: [0]*5); AD = collections.defaultdict(lambda: [0]*5)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv')):
    for n, cs in NM.items():
        if r['campaign'] in cs or r['campaign'].startswith(n):
            v = [float(r[k] or 0) for k in ('cost', 'imp', 'link_clicks', 'video_3s', 'purchases')]
            for i in range(5): A[n, r['date']][i] += v[i]; AD[n, r['ad_id'], r['ad'], r['date']][i] += v[i]
A['高見えレザードアポケット', '2026-12-25'] = [5670, 898, 14, 417, 0]; A['スマートノーズEMS美顔器', '2026-12-25'] = [4858, 1306, 38, 430, 0]
S['高見えレザードアポケット', '2026-12-25'] = [3980, 0]
out = []
for n in NM:
    out.append(f'■ {n}（原価 {C[n]}）日｜広告費｜CPM｜3秒｜見た人が押す｜CTR｜押した人｜1人｜個数｜個数÷押した人｜倍率｜利益')
    days = sorted(d for k, d in A if k == n and d >= '2026-12-08')
    for d in days:
        co, im, ck, v3, _ = A[n, d]; g, dc = S[n, d]; net = g + dc if dc < 0 else g - dc; u = round(g / P[n]); gp = net - u*C[n]
        if co < 100 and not u: continue
        out.append(f"{d[5:]}｜{co:,.0f}｜{co/im*1000 if im else 0:,.0f}｜{v3/im if im else 0:.0%}｜{ck/v3 if v3 else 0:.1%}｜{ck/im if im else 0:.2%}｜{ck:.0f}｜{co/ck if ck else 0:.0f}｜{u}｜{u/ck if ck else 0:.1%}｜{gp/co if co else 0:.2f}｜{gp-co:+,.0f}")
    for lab, lo, hi in (('12/01〜12/16', '2026-12-01', '2026-12-16'), ('12/17〜12/25', '2026-12-17', '2026-12-25'), ('12/19〜12/25', '2026-12-19', '2026-12-25'), ('12/22〜12/25', '2026-12-22', '2026-12-25')):
        ds = [d for k, d in list(A) if k == n and lo <= d <= hi]; t = [sum(A[n, d][i] for d in ds) for i in range(5)]
        if not t[0]: continue
        u = sum(round(S[n, d][0]/P[n]) for d in ds); net = sum(S[n, d][0] - abs(S[n, d][1]) for d in ds); gp = net - u*C[n]
        out.append(f"{lab}: 広告費 {t[0]:,.0f}・CPM {t[0]/t[1]*1000:,.0f}・3秒 {t[3]/t[1]:.0%}・押す {t[2]/t[3]:.1%}・CTR {t[2]/t[1]:.2%}・{t[2]:.0f}人・1人 {t[0]/t[2]:.0f}円・{u}個（{u/t[2]:.1%}）・倍率 {gp/t[0]:.2f}・{gp-t[0]:+,.0f}・来た1人から残る粗利 {gp/t[2]:.0f}")
open('scripts/daily/ic1225/nose/nose_1225.txt', 'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
