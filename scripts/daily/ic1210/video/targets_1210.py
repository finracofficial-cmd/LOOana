# -*- coding: utf-8 -*-
"""② 3秒まで見た割合・③ 見た人が押す割合 の目安（45%・8%）を、4/2〜12/8 に出た動画の広告で確かめる（2026-12-10）。
入力: data/daily/daily_ad_video.csv（Meta・広告ごと日ごと。4/1〜12/9）。
「最初の2日」＝ 配信のかたまり（表示のない日が7日を超えたら別のかたまり）の最初の2日。表示 2,000 未満は数が少ないので除く。
「続いた」＝ そのかたまりで10万円以上使われた（予算を上げた・置いたまま＝倍率が良かった、の代わりの目印。倍率そのものではない）。"""
import csv, collections, math, statistics as st, datetime as dt, os
os.chdir('/home/user/LOOana')
V = collections.defaultdict(dict); NAME = {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    V[r['ad_id']][r['date']] = [float(r[k]) for k in ('cost', 'imp', 'link_clicks', 'video_3s', 'purchases')]; NAME[r['ad_id']] = (r['campaign'], r['adset'], r['ad'])
out = []
def P(s=''): print(s); out.append(s)
rows = []
for a, days in V.items():
    if 'カタログ' in NAME[a][0]: continue
    ds = sorted(d for d in days if days[d][1] > 0)
    runs = [[ds[0]]]
    for x, y in zip(ds, ds[1:]):
        if (dt.date.fromisoformat(y) - dt.date.fromisoformat(x)).days > 7: runs.append([y])
        else: runs[-1].append(y)
    for ru in runs:
        if ru[0] <= '2026-04-01' or ru[0] > '2026-12-07': continue
        s = [sum(days[d][i] for d in ru[:2]) for i in range(5)]; t = [sum(days[d][i] for d in ru) for i in range(5)]
        if s[1] < 2000 or s[3] == 0 or s[2] == 0: continue
        rows.append(dict(start=ru[0], name=NAME[a], p2=s[3] / s[1], p3=s[2] / s[3], cpc=s[0] / s[2], cpm=s[0] / s[1] * 1000, tot=t[0], tcpc=t[0] / t[2] if t[2] else 0, restart=len(runs) > 1 and ru is not runs[0]))
P(f'■ 最初の2日の ②③ と、その後（4/2〜12/7 に始まった動画の配信 {len(rows)} 本・表示 2,000 以上）')
q = lambda x: '／'.join(f'{v:.1%}' if v < 1 else f'{v:.0f}' for v in st.quantiles(x, n=4))
P(f"  四分位（下から25%／真ん中／上から25%）: ② {q([r['p2'] for r in rows])}・③ {q([r['p3'] for r in rows])}・1人呼ぶ値段 {q([r['cpc'] for r in rows])}円")
def grp(r):
    return '①両方届いた' if r['p2'] >= .45 and r['p3'] >= .08 else '②3秒だけ' if r['p2'] >= .45 else '③押すだけ' if r['p3'] >= .08 else '④どちらも届かず'
G = collections.defaultdict(list)
for r in rows: G[grp(r)].append(r)
P('  目安（② 45%・③ 8%）で分けると:')
for g in sorted(G):
    v = G[g]
    P(f"    {g}: {len(v):>3}本｜続いた（10万円以上） {sum(x['tot'] >= 100000 for x in v):>2}本（{sum(x['tot'] >= 100000 for x in v)/len(v):.0%}）｜最初2日の1人呼ぶ値段 中央 {st.median(x['cpc'] for x in v):.0f}円｜そのかたまりの通算 中央 {st.median(x['tcpc'] for x in v):.0f}円")
lg = lambda k: [math.log(r[k]) for r in rows]
def corr(a, b):
    ma, mb = st.mean(a), st.mean(b); return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
P(f"  相関（対数）: 1人呼ぶ値段 と ② {corr(lg('cpc'), lg('p2')):+.2f}・③ {corr(lg('cpc'), lg('p3')):+.2f}・見せる値段 {corr(lg('cpc'), lg('cpm')):+.2f}｜② と 見せる値段 {corr(lg('p2'), lg('cpm')):+.2f}｜② と ③ {corr(lg('p2'), lg('p3')):+.2f}")
# 見せる値段をそろえたとき ② は効くか（回帰: log cpc = a + b log cpm + c log p2 + d log p3 は恒等式なので、代わりに ② を見せる値段で説明した残りと 1人の値段）
P('  （1人呼ぶ値段 ＝ 見せる値段 ÷（1,000 × ② × ③）は定義どおり。② が高い動画は見せる値段も高い＝年配・高い枠に出ているとき3秒見られやすい、と合う形。② の高さが1人呼ぶ値段の安さにつながりにくいのはこのため）')
P()
P('  出した日順（最初の2日）:')
for r in sorted(rows, key=lambda r: r['start']):
    P(f"    {r['start']} {r['name'][0]}｜{r['name'][1]}｜広告{r['name'][2]}{'（出し直し）' if r['restart'] else ''}: ② {r['p2']:.1%}・③ {r['p3']:.1%}・1人 {r['cpc']:.0f}円・見せる {r['cpm']:.0f}円 → 通算 {r['tot']:,.0f}円・1人 {r['tcpc']:.0f}円 [{grp(r)[1:]}]")
open('scripts/daily/ic1210/video/targets_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
