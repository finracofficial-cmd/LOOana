# -*- coding: utf-8 -*-
"""12/24 13時台 ユーザー「それだと直近落ちてるのをさ回復できなくない？対処できないよな？」
落ちた商品を「翌朝すぐ2割下げる」のと「3日待ってから下げる」のとで、いくら違ったか（11/08〜12/21 の朝・freq_1224 と同じ商品と日）。新しい取得なし。"""
import io, contextlib, statistics as st, os
os.chdir('/home/user/LOOana')
src = open('scripts/daily/ic1224/freq/freq_1224.py', encoding='utf-8').read().split("out.append('# ③")[0].split("# ③ 予算を動かした回数")[0]
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(src, g)
R, days, rows, ratio = g['R'], g['days'], g['rows'], g['ratio']
assert len(rows) == 316
out = ['# 落ちた商品（広告費 3,000円/日以上・10商品）が、そのあと3日どうなったか と「すぐ2割下げる」の効き目（1日あたり・下げた分の広告費 ×（1 − そのあとの倍率））']
def grp(lab, f):
    v = [(n, d, y) for n, d, y, p in rows if f(n, days.index(d), p)]
    if not v: out.append(f'  {lab}: なし'); return
    eff = []; tot = [0, 0]
    for n, d, y in v:
        j = days.index(d); a = sum(R[n][x][1] for x in days[j:j+3]) / 3; m = sum(R[n][x][0] for x in days[j:j+3]) / 3
        eff.append(.2 * a * (1 - y)); tot[0] += m; tot[1] += a
    out.append(f'  {lab}: のべ{len(v)}日・{len(set(x[0] for x in v))}商品 → そのあと3日の倍率 合計で {tot[0]/tot[1]:.2f}・1.25 以上に戻った {sum(x[2] >= 1.25 for x in v)}・1.0 未満のまま {sum(x[2] < 1 for x in v)}｜すぐ2割下げた場合の利益の差 1日 {st.mean(eff):+,.0f}円（いちばん効いた {max(eff):+,.0f}・いちばん損 {min(eff):+,.0f}）')
two = lambda n, j: ratio(n, days[j-2:j]); three = lambda n, j: ratio(n, days[j-3:j])
grp('前日だけ 1.0 未満（7日は 1.25 以上）', lambda n, j, p: p[0] < 1 and p[4] >= 1.25)
grp('前日も7日も 1.25 未満', lambda n, j, p: p[0] < 1.25 and p[4] < 1.25)
grp('直近2日の合計が 1.0 未満', lambda n, j, p: p[1] < 1)
grp('直近3日の合計が 1.0 未満', lambda n, j, p: p[2] < 1)
grp('直近3日の合計が 1.0 未満 かつ 7日 1.25 未満', lambda n, j, p: p[2] < 1 and p[4] < 1.25)
grp('比べる元: 全部の日', lambda n, j, p: True)
open('scripts/daily/ic1224/freq/drop_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
