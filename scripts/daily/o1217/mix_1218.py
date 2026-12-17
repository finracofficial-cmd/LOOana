# -*- coding: utf-8 -*-
"""12/18 定例: 12/17 の夕方に落ちた2つの広告セット（ナノガラス脱毛パッド２・スマートノーズEMS美顔器v2）の配信面と年代（12/13〜12/17・終日・Meta）。
＋ 12/12〜12/18 の見張り（1,000回で押す人・表示1万回あたりの購入）のまとめ。数字はファイルから読む。"""
import json, collections, os
os.chdir('/home/user/LOOana/scripts/daily/o1217')
def rows(fn):
    L = json.load(open(fn))['data']['data'].split('\n')[1:]
    return [[(None if x == 'null' else x) for x in l.strip().split(',')] for l in L if l.strip()]
out = []
def P(s=''): print(s); out.append(s)
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0])); Pl = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0]))
for d, s, age, c, i, k, atc, pu in rows('meta_mix_age_1213_1217_raw.json'):
    g = 'young' if age in ('18-24', '25-34') else 'other'
    for key in (g, 'all'):
        x = A[(s, d)][key]; x[0] += int(c); x[1] += int(i); x[2] += int(k or 0); x[3] += int(atc or 0); x[4] += int(pu or 0)
for d, s, pp, pos, c, i, k, atc, pu in rows('meta_mix_place_1213_1217_raw.json'):
    g = 'reels' if pos == 'instagram_reels' else 'other'
    for key in (g, 'all'):
        x = Pl[(s, d)][key]; x[0] += int(c); x[1] += int(i); x[2] += int(k or 0); x[3] += int(atc or 0); x[4] += int(pu or 0)
P('■ 2つの広告セットの配信面と年代（広告費の割合・Meta が数えたカート÷クリック・購入÷クリック｜12/13〜12/17・終日）')
for s in ('スマートノーズEMS美顔器v2', 'ナノガラス脱毛パッド２'):
    P(f'  {s}')
    for d in ('2026-12-13', '2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17'):
        a = A[(s, d)]; p = Pl[(s, d)]; al = a['all']; y = a['young']; o = a['other']; r = p['reels']; assert abs(al[0] - p['all'][0]) <= 3, (al, p['all'])
        P(f"    {d[5:]}: 広告費 {al[0]:,}・リール {r[0]/al[0]:.0%}・18〜34歳 {y[0]/al[0]:.0%}｜クリック {al[2]}（1人 {al[0]/al[2]:.0f}円）・カート÷クリック {al[3]/al[2]:.1%}（18〜34歳 {y[3]/max(1,y[2]):.1%}・35歳以上 {o[3]/max(1,o[2]):.1%}｜リール {r[3]/max(1,r[2]):.1%}・ほかの面 {p['other'][3]/max(1,p['other'][2]):.1%}）・購入 {al[4]}（÷クリック {al[4]/al[2]:.2%}）")
# 見張り（アカウント・日ごと）
MA = {}
for l in open('meta_acct_daily_1004_1217.txt'):
    if l[0] != '#': q = l.strip().split(','); MA[q[0]] = [int(x) for x in q[1:]]   # cost, imp, reach, clicks, lpv, atc, purchase
def acc(ds): return [sum(MA[d][i] for d in ds) for i in (0, 1, 3, 6)]
days = lambda a, b: [d for d in sorted(MA) if a <= d <= b]
P('')
P('■ 見張り（12/12〜12/17・アカウント）: 1,000回で押す人・表示1万回あたりの購入（Meta 計上）・1,000回見せる値段')
for lab, ds in (('11/18〜24（比べる元）', days('2026-11-18', '2026-11-24')), ('11/30〜12/07（Amazon の本セール）', days('2026-11-30', '2026-12-07')), ('12/08〜12/11（楽天の終盤）', days('2026-12-08', '2026-12-11')), ('12/12〜12/17（セールの谷間・6日）', days('2026-12-12', '2026-12-17'))):
    x = acc(ds); P(f"  {lab}: 押す人 {x[2]/x[1]*1000:.1f}人・購入 {x[3]/x[1]*1e4:.2f}件・見せる値段 {x[0]/x[1]*1000:,.0f}円・1人呼ぶ値段 {x[0]/x[2]:.0f}円")
P('  日ごと: ' + '｜'.join(f"{d[5:]} {MA[d][3]/MA[d][1]*1000:.1f}人・{MA[d][6]/MA[d][1]*1e4:.2f}件" for d in days('2026-12-12', '2026-12-17')))
open('mix_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
