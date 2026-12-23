# -*- coding: utf-8 -*-
# 夜（20〜23時台）・午前（9〜11）・昼夕（12〜19）の CVR を、モールの大型セールの時期ごとに（11/02〜12/23）
import json, math, datetime as dt
D = json.load(open('shop_hours_raw.json'))['data']; H = {}
for k in ('h2', 'h1'):
    for r in D[k]['tableData']['rows']:
        H[(r['day'][:10], int(r['hour_of_day']))] = (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout']))
out = []; P = lambda s: out.append(s)
def days(a, b):
    x, e = dt.date.fromisoformat(a), dt.date.fromisoformat(b); o = []
    while x <= e:
        if x.isoformat() != '2026-12-14': o.append(x.isoformat())
        x += dt.timedelta(1)
    return o
def S(ds, hs): return [sum(H.get((d, h), (0,0,0))[i] for d in ds for h in hs) for i in range(3)]
le = lambda k, m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
B = {'朝 0〜8': range(9), '午前 9〜11': range(9, 12), '昼夕 12〜19': range(12, 20), '夜 20〜23': range(20, 24), '全部': range(24)}
G = [('セールなし 11/02〜19', days('2026-11-02', '2026-11-19')), ('楽天BF 11/20〜26', days('2026-11-20', '2026-11-26')), ('Amazon BF 11/27〜12/3', days('2026-11-27', '2026-12-03')), ('Amazon BF＋楽天スーパーSALE 12/4〜10', days('2026-12-04', '2026-12-10')), ('谷間 12/11〜16', days('2026-12-11', '2026-12-16')), ('いまのセール 12/17〜22', days('2026-12-17', '2026-12-22'))]
for n, hs in B.items():
    P('■ '+n)
    base = S(days('2026-11-02', '2026-12-16'), hs)
    for g, ds in G:
        s, c, o = S(ds, hs); m = s*base[2]/base[0]; mc = s*base[1]/base[0]
        P(f'  {g}: 来訪 {s:,}｜カート {c/s:.2%}｜CVR {o/s:.2%}（{o}件・見込み {m:.1f}・この数以下 {le(o, m):.1%}）｜カートの見込み {mc:.0f}→{c}（以下 {le(c, mc):.1%}）')
P('■ 夜 20〜23時台を1日ずつ（CVR）')
ds = days('2026-11-02', '2026-12-22'); v = [(S([d], range(20, 24)), d) for d in ds]
P('  '+'・'.join(f"{d[5:]} {t[2]/t[0]:.1%}" for t, d in v))
r6 = [(sum(S([ds[i+j]], range(20,24))[2] for j in range(6))/sum(S([ds[i+j]], range(20,24))[0] for j in range(6)), ds[i]) for i in range(len(ds)-5)]
P('  6夜つづきの窓で低い順: '+'・'.join(f'{d[5:]}〜 {x:.2%}' for x, d in sorted(r6)[:8])+f'（全部で {len(r6)} 個）')
open('night_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
