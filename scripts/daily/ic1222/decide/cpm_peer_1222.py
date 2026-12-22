# -*- coding: utf-8 -*-
"""12/22 17時台 ユーザー「cpmたかいとほかのecも苦戦してそうだね。どうなんだろう調べてみてよ」
同業（Supermetrics の peer_benchmarks・Meta 広告・世界・業種ごと500〜1000社以上・週の真ん中を最新週=100にした指数）と LOOTY を、同じ月曜始まりの週で並べる。
LOOTY は ①アカウント全体 ②同じ広告セットどうし（前の週と今の週の両方で 300表示以上の広告セットだけ・前の週の表示の割合でそろえて掛けつないだ指数）。"""
import json, csv, collections, datetime as dt
out = []
def P(s): print(s); out.append(s)
P1 = json.load(open('peer_personalcare_raw.json'))['data']; P2 = json.load(open('peer_carparts_raw.json'))['data']
w1 = {w['week_start']: w for w in P1['weekly_trends']}; w2 = {w['week_start']: w for w in P2['weekly_trends']}
D = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0]))
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    d = dt.date.fromisoformat(r['date']); k = (d - dt.timedelta(d.weekday())).isoformat()
    if k < '2026-09-21': continue
    v = D[k][(r['campaign'], r['adset'])]; v[0] += float(r['cost']); v[1] += int(r['imp'] or 0); v[2] += int(r['link_clicks'] or 0)
W = sorted(D); idx = {W[0]: 1.0}; ixc = {W[0]: 1.0}
for a, b in zip(W, W[1:]):
    ks = [k for k in D[a] if k in D[b] and D[a][k][1] >= 300 and D[b][k][1] >= 300]
    base = sum(D[a][k][0] for k in ks); now = sum(D[a][k][1] * D[b][k][0] / D[b][k][1] for k in ks)
    idx[b] = idx[a] * now / base
acc = {w: sum(v[0] for v in D[w].values()) / sum(v[1] for v in D[w].values()) * 1000 for w in W}
cpc = {w: sum(v[0] for v in D[w].values()) / sum(v[2] for v in D[w].values()) for w in W}
B = '2026-10-05'
P('■ 1,000回見せる値段（CPM）: 10/5 の週を 100 にした指数')
P('  週（月曜）｜同業 美容・日用品｜同業 車用品｜LOOTY 全体（円）｜LOOTY 同じ広告どうし｜LOOTY 1人呼ぶ値段')
for w in W:
    a = f"{w1[w]['cpm_index']/w1[B]['cpm_index']*100:.0f}" if w in w1 else '—'; b = f"{w2[w]['cpm_index']/w2[B]['cpm_index']*100:.0f}" if w in w2 else '—'
    P(f"  {w[5:]}｜{a}｜{b}｜{acc[w]/acc[B]*100:.0f}（{acc[w]:,.0f}円）｜{idx[w]/idx[B]*100:.0f}｜{cpc[w]:.0f}円")
P(f"  同業の年はじめから今までの前年比〔yoy〕: 美容・日用品 CPM {P1['yoy_changes']['cpm']['change_pct']:+.1f}%・車用品 {P2['yoy_changes']['cpm']['change_pct']:+.1f}%（同業の対象は世界・どの国かの内訳は無い）")
m1 = P1['account_metrics']; s1 = P1['sector_benchmarks']
P(f"  90日（{P1['benchmark_window']['window_start']}〜{P1['benchmark_window']['window_end']}・ドル）: LOOTY CPM {m1['cpm']:.2f}・クリック率 {m1['link_ctr']:.2f}%・1クリック {m1['link_cpc']:.2f}｜同業の真ん中 {s1['cpm']['p50']:.2f}・{s1['link_ctr']['p50']:.2f}%・{s1['link_cpc']['p50']:.2f}（上から4分の1 {s1['cpm']['p75']:.2f}・{s1['link_ctr']['p75']:.2f}%・{s1['link_cpc']['p75']:.2f}）")
open('cpm_peer_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# 掛けつなぎは新しい広告の出入りで膨らみやすいので、両方の週に出ている広告セットだけで直接比べる
P(''); P('■ 直接の比べ（両方の週で 1,000表示以上の広告セットだけ・前の週の表示の割合でそろえる）')
for a, b in (('2026-10-05', '2026-12-07'), ('2026-10-05', '2026-12-14'), ('2026-11-16', '2026-12-07'), ('2026-11-16', '2026-12-14')):
    ks = [k for k in D[a] if k in D[b] and D[a][k][1] >= 1000 and D[b][k][1] >= 1000]
    n = sum(D[a][k][1] for k in ks); c0 = sum(D[a][k][0] for k in ks); c1 = sum(D[a][k][1] * D[b][k][0] / D[b][k][1] for k in ks)
    P(f"  {a[5:]} → {b[5:]}: ×{c1/c0:.2f}（{len(ks)}本・前の週の表示の {n/sum(v[1] for v in D[a].values()):.0%}）｜全体 ×{acc[b]/acc[a]:.2f}｜同業 美容・日用品 " + (f"×{w1[b]['cpm_index']/w1[a]['cpm_index']:.2f}・車用品 ×{w2[b]['cpm_index']/w2[a]['cpm_index']:.2f}" if b in w1 else '—') + '｜' + '・'.join(f"{k[1][:10]} ×{(D[b][k][0]/D[b][k][1])/(D[a][k][0]/D[a][k][1]):.2f}" for k in ks))
open('cpm_peer_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
