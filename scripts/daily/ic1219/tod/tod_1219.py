# 12/19 17時台 ユーザー「昼過ぎから18時くらいまでいつも売れ行き低下する、0-4時も一緒」
# 11/20〜12/18（12/14 Meta障害日を除く28日）を時間ごとに: 来訪・注文・注文/来訪・広告費・注文/広告費1万円・売上/広告費
import json, collections, math, re
S = json.load(open('shop_hourly_1120_1218_raw.json'))['data']
M = json.load(open('meta_hourly_1120_1218_raw.json'))['data']['data'].splitlines()[1:]
EX = {'2026-12-14'}
V = collections.defaultdict(float); C = collections.defaultdict(float); O = collections.defaultdict(float)
G = collections.defaultdict(float); SP = collections.defaultdict(float); K = collections.defaultdict(float)
days = set()
for r in S['s']['tableData']['rows']:
    if r['day'] in EX: continue
    h = int(r['hour_of_day']); days.add(r['day'])
    V[h] += float(r['sessions']); C[h] += float(r['sessions_with_cart_additions'])
for r in S['o']['tableData']['rows']:
    if r['day'] in EX: continue
    h = int(r['hour_of_day'])
    O[h] += float(r['orders']); G[h] += float(r['gross_sales']) - float(r['discounts'])
for l in M:
    p = next(iter([l.strip()]))
    m = re.match(r'(\d{4}-\d\d-\d\d),"(\d\d):', p)
    if not m or m.group(1) in EX: continue
    f = p.split(',')
    h = int(m.group(2)); SP[h] += float(f[2] or 0); K[h] += float(f[4] if f[4] != "null" else 0)
nd = len(days)
assert nd == 28, nd
TV, TO, TS, TG = sum(V.values()), sum(O.values()), sum(SP.values()), sum(G.values())
pr = TO / TV
out = [f'11/20〜12/18（12/14 除く {nd}日）・時間ごとの1日あたり平均',
       f'全体: 来訪/日 {TV/nd:.0f}・注文/日 {TO/nd:.1f}・注文/来訪 {pr:.2%}・広告費/日 {TS/nd:,.0f}・広告費1万円あたり注文 {TO/TS*1e4:.2f}・売上÷広告費 {TG/TS:.2f}',
       '時｜来訪/日｜注文/日｜注文/来訪（±2σ）｜カート/来訪｜広告費/日｜1万円あたり注文｜売上÷広告費｜1人呼ぶ値段']
for h in range(24):
    e = V[h] * pr; sd = math.sqrt(e) / V[h]
    out.append(f'{h:2d}｜{V[h]/nd:5.0f}｜{O[h]/nd:4.1f}｜{O[h]/V[h]:.2%}（{pr-2*sd:.2%}〜{pr+2*sd:.2%}）｜{C[h]/V[h]:.1%}｜{SP[h]/nd:6,.0f}｜{O[h]/SP[h]*1e4:.2f}｜{G[h]/SP[h]:.2f}｜{SP[h]/K[h]:.0f}円')
blocks = [('0〜4時', range(0, 5)), ('5〜8時', range(5, 9)), ('9〜12時', range(9, 13)), ('13〜17時', range(13, 18)), ('18〜23時', range(18, 24))]
out.append(''); out.append('時間帯｜来訪の割合｜注文の割合｜広告費の割合｜注文/来訪｜1万円あたり注文｜売上÷広告費｜1人呼ぶ値段')
chi = 0
for name, rg in blocks:
    v = sum(V[h] for h in rg); o = sum(O[h] for h in rg); s = sum(SP[h] for h in rg); g = sum(G[h] for h in rg); k = sum(K[h] for h in rg)
    chi += (o - v * pr) ** 2 / (v * pr)
    out.append(f'{name}｜{v/TV:.1%}｜{o/TO:.1%}｜{s/TS:.1%}｜{o/v:.2%}｜{o/s*1e4:.2f}｜{g/s:.2f}｜{s/k:.0f}円')
out.append(f'注文/来訪の時間帯の差のカイ二乗 {chi:.1f}（自由度4・9.5 を超えると偶然では起きにくい）')
# 広告費あたり注文の時間帯差（注文数ベースの検定）
ps = TO / TS; chi2 = 0
for name, rg in blocks:
    s = sum(SP[h] for h in rg); o = sum(O[h] for h in rg); chi2 += (o - s * ps) ** 2 / (s * ps)
out.append(f'広告費あたり注文の時間帯の差のカイ二乗 {chi2:.1f}（同じ物差し）')
open('tod_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))

# 日ごとに見て、その時間帯がその日の平均より悪かった日が何日あるか（日ごとのぶれ込み）
dayO = collections.defaultdict(lambda: collections.defaultdict(float)); dayS = collections.defaultdict(lambda: collections.defaultdict(float)); dayV = collections.defaultdict(lambda: collections.defaultdict(float))
for r in S['o']['tableData']['rows']:
    if r['day'] in EX: continue
    dayO[r['day']][int(r['hour_of_day'])] += float(r['orders'])
for r in S['s']['tableData']['rows']:
    if r['day'] in EX: continue
    dayV[r['day']][int(r['hour_of_day'])] += float(r['sessions'])
for l in M:
    m = re.match(r'(\d{4}-\d\d-\d\d),"(\d\d):', l.strip())
    if not m or m.group(1) in EX: continue
    f = l.strip().split(','); dayS[m.group(1)][int(m.group(2))] += float(f[2] or 0)
out.append(''); out.append('時間帯｜その日の平均より「広告費あたり注文」が低かった日（28日中）｜その時間帯の比（その日の平均=1）の真ん中｜注文/来訪が低かった日')
for name, rg in blocks + [('17時台だけ', range(17, 18))]:
    lo = 0; los = 0; rs = []
    for d in sorted(dayO):
        to = sum(dayO[d].values()); ts = sum(dayS[d].values()); tv = sum(dayV[d].values())
        o = sum(dayO[d][h] for h in rg); s = sum(dayS[d][h] for h in rg); v = sum(dayV[d][h] for h in rg)
        r1 = (o / s) / (to / ts); rs.append(r1)
        lo += r1 < 1; los += (o / v) < (to / tv)
    rs.sort()
    out.append(f'{name}｜{lo}/28｜×{rs[len(rs)//2]:.2f}（4分の1 ×{rs[7]:.2f}〜×{rs[20]:.2f}）｜{los}/28')
open('tod_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out[-7:]))
