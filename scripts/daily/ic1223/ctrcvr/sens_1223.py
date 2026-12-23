# -*- coding: utf-8 -*-
import statistics as st, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/ctrcvr_1223.py', encoding='utf-8').read())
o3 = []
def P3(s): print(s); o3.append(s)
def cut(lab, rs, k, c):
    for n, s in ((f'{lab} {c}以上', [r for r in rs if r[k] >= c]), (f'{lab} {c}未満', [r for r in rs if r[k] < c])):
        P3(f"  {n}: {len(s)}本・当たり {sum(r['nh'] >= 1 for r in s)}本・倍率の真ん中 {st.median(r['rat'] for r in s):.2f}・1.25以上 {sum(r['rat'] >= 1.25 for r in s)}本")
for name, rs in (('全部 37本', R2), ('7/17 以降に初めて', [r for r in R2 if r['first'] >= '2026-07-17']), ('9月以降に初めて', [r for r in R2 if r['first'] >= '2026-09-01']), ('200クリック以上', [r for r in R2 if r['clk'] >= 200])):
    P3(f'■ {name}（{len(rs)}本）')
    cut('クリック率', rs, 'ctr', 0.038); cut('見た人が押す', rs, 'v3', 0.08); cut('来た100人の個数', rs, 'u100', 4.3); cut('来た100人の個数', rs, 'u100', 4.7)
    a = [r['rat'] for r in rs]
    P3('  倍率との順位の相関: ' + '・'.join(f"{n} {spear([r[k] for r in rs], a):+.2f}" for k, n in (('ctr', 'クリック率'), ('v3', '見た人が押す'), ('u100', '来た100人の個数'), ('gpc', '残る粗利'), ('cpc', '1人呼ぶ値段'))))
t2 = [r for r in R2 if r['t3'] is not None and r['first'] >= '2026-07-17']
P3('■ 最初の2日の 見た人が押す割合（7/17 以降・12/13 と同じ切り方・いまの一覧）')
cut('最初の2日', t2, 't3', 0.08)
open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/sens_1223.txt', 'w', encoding='utf-8').write('\n'.join(o3) + '\n')
