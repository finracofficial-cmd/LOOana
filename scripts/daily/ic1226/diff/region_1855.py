# -*- coding: utf-8 -*-
"""12/26 18:55 ごろ「やってくれ」: 雪・雨だった地域で、来た人がカートに入れなかったのか（0〜17時台・今日 ↔ 12/01〜12/25）。まとまりの分け方は Claude"""
import json, math, sys
d = json.load(open(sys.argv[1])); T, B = d['T'], d['B']
SNOW = 'Osaka Hyōgo Kyoto Shiga Fukuoka Okayama Kumamoto Shimane Tottori Hiroshima Yamaguchi Nagasaki Saga Oita Hokkaido Niigata Toyama Ishikawa Fukui Aomori Akita Yamagata'.split()
KANTO = 'Tokyo Kanagawa Saitama Chiba Ibaraki Tochigi Gunma'.split()
grp = lambda r: '地域が分からない' if r == 'null' else '寒波・雪の地域' if r in SNOW else '関東7都県（昼ごろ雪や雨）' if r in KANTO else 'そのほか'
le = lambda k, m: sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(k + 1))
out = []; R = {}
for g in ('寒波・雪の地域', '関東7都県（昼ごろ雪や雨）', 'そのほか', '地域が分からない'):
    t = [sum(v[i] for r, v in T.items() if grp(r) == g) for i in range(3)]; b = [sum(v[i] for r, v in B.items() if grp(r) == g) for i in range(3)]; R[g] = (t, b)
    e = t[0] * b[1] / b[0]; q = t[0] * b[2] / b[0]
    out.append(f"{g}: 今日 {t[0]}人 カート{t[1]}（{t[1]/t[0]:.1%}）買った{t[2]}（{t[2]/t[0]:.1%}）｜ふだん {b[1]/b[0]:.1%}・{b[2]/b[0]:.1%}｜見込みカート {e:.1f}（÷ {t[1]/e:.2f}・この数以下 {le(t[1], e):.0%}）買った {q:.1f}")
def z(a, b):
    pa, pb = a[1] / a[0], b[1] / b[0]; p = (a[1] + b[1]) / (a[0] + b[0]); return pa, pb, (pa - pb) / math.sqrt(p * (1 - p) * (1 / a[0] + 1 / b[0]))
w = [sum(x) for x in zip(R['寒波・雪の地域'][0], R['関東7都県（昼ごろ雪や雨）'][0])]; o = [sum(x) for x in zip(R['そのほか'][0], R['地域が分からない'][0])]
out.append('今日どうし 雪・雨 ↔ ほか（不明を含む）: %.1f%% ↔ %.1f%%・z %.1f ／ 不明を除くと %.1f%% ↔ %.1f%%・z %.1f' % tuple(x for y in (z(w, o), z(w, R['そのほか'][0])) for x in (y[0] * 100, y[1] * 100, y[2])))
open('scripts/daily/ic1226/diff/region_1855.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
