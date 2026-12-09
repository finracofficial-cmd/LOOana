# -*- coding: utf-8 -*-
"""動画の出来（② 3秒まで見た割合・③ 見た人が押す割合）を毎朝見る（2026-12-10 ユーザー「2と3の検証はプロセスにいれようか」）。

使い方:
  python3 scripts/video_check.py 2026-12-09      # その日を「昨日」として見る
入力: data/daily/daily_ad_video.csv（Meta・広告ごと・日ごと。scripts/video_append.py で入れる）

考え方:
  1人呼ぶ値段 ＝ 1,000回見せる値段 ÷（1,000 × ② × ③）
    ② 3秒まで見た割合 ＝ 3秒まで見た ÷ 表示（動画の出だしで止まってもらえたか）
    ③ 見た人が押す割合 ＝ リンクのクリック ÷ 3秒まで見た（中身で押したくなったか）
    クリック率 ＝ ② × ③
  見せる値段は相場で動かせない。動画で動かせるのは ② と ③ だけ。
  続ける・止める・予算は、これまでどおり 1人呼ぶ値段と倍率で決める。②③ は「次の動画でどこを直すか」を決めるのに使う
    ② が低い → 出だしの3秒（最初の画・文字）を変える／③ が低い → 中身（何が良いのか・使う場面・値段の見せ方）を変える
目安（2026-12-10 に 4/2〜12/7 に始まった動画の配信 131本で確かめた・scripts/daily/ic1210/video/targets_1210.txt）:
  ③ 見た人が押す割合 8% ＝ 131本の真ん中。1人呼ぶ値段との結びつきは ③ が強い（相関 −0.68）・② はほぼ無い（−0.07）
    夏の売れ筋の最初の2日は ③ 12〜19%（形状記憶日傘 14.9%・4WAY ハンディファン 18.8%・卓上冷感クーラー 19.1%・害虫ブロッカー 13.4%）
  ② 3秒まで見た割合 は見せる値段と一緒に高くなる（相関 +0.62。年配・高い枠ほど3秒見る）。② だけ 45% 以上で ③ が 8% 未満の 8本は
    続いた 38%・最初2日の1人 136円（どちらも届かない 55本は 40%・125円）＝ ② の高さだけでは安くならない
  → 新しい動画は ③ を 8% と比べる。② は「同じ商品のほかの動画（同じ日）」「同じ広告の前の数字」とだけ比べる
    （同じ相手・同じ値段の枠の中で ② が落ちた＝出だしで止まってもらえなくなった、と読める。例: 伸縮ガラスクリーナー 主 の広告A 9月 54.6% → いま 44.3%）
ぶれ: ② は3秒まで見た数、③ はクリック数からの ±2σ（日ごとの揺れは入っていないので、これより少し広い）。店全体の ②③ が同時に動いた分は差し引いて見る。"""
import csv, sys, math, collections, datetime as dt
R = __file__.rsplit('/scripts/', 1)[0] + '/'
D = sys.argv[1]
day = lambda k: (dt.date.fromisoformat(D) - dt.timedelta(k)).isoformat()
span = lambda a, b: [day(k) for k in range(b, a - 1, -1)]   # k 日前〜
V = collections.defaultdict(dict); NAME = {}
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    V[r['ad_id']][r['date']] = [float(r[k]) for k in ('cost', 'imp', 'link_clicks', 'video_3s', 'purchases')]
    NAME[r['ad_id']] = (r['campaign'], r['adset'], r['ad'])
assert any(D in v for v in V.values()), f'{D} の行がない（先に video_append.py）'
FIRST_CSV = min(d for v in V.values() for d in v)
def S(aid, ds): v = [V[aid].get(d, [0] * 5) for d in ds]; return [sum(x[i] for x in v) for i in range(5)]
def fm(s):
    cost, imp, clk, v3, pur = s
    if imp == 0 or v3 == 0 or clk == 0: return '—'
    return f"②{v3/imp:5.1%} ③{clk/v3:5.1%} 1人{cost/clk:4.0f}円 見せる{cost/imp*1000:5.0f}円 表示{imp:>6,.0f}"
def ratio(a, b, which):
    """a ÷ b と、±2σ（数から）"""
    if which == 2: pa, pb, na, nb = a[3] / a[1], b[3] / b[1], a[3], b[3]
    else: pa, pb, na, nb = a[2] / a[3], b[2] / b[3], a[2], b[2]
    s = math.sqrt(max(1 - min(pa, .99), .01) / max(na, 1) + max(1 - min(pb, .99), .01) / max(nb, 1))
    return pa / pb, math.exp(2 * s) - 1
R3, P7, Y = span(0, 2), span(3, 9), [D]
run = [a for a in V if V[a].get(D, [0, 0])[1] > 0 and S(a, span(0, 9))[3] > 0 and 'カタログ' not in NAME[a][0]]
run.sort(key=lambda a: (NAME[a][0], NAME[a][1], NAME[a][2]))
first = {a: min(d for d in V[a] if V[a][d][1] > 0) for a in run}
def runs(a):
    """配信のかたまり（表示のない日が7日以上続いたら別のかたまり＝止めてから出し直し）"""
    ds = sorted(d for d in V[a] if V[a][d][1] > 0); out = [[ds[0]]]
    for x, y in zip(ds, ds[1:]):
        if (dt.date.fromisoformat(y) - dt.date.fromisoformat(x)).days > 7: out.append([y])
        else: out[-1].append(y)
    return out
RUNS = {a: runs(a) for a in run}
start = {a: RUNS[a][-1][0] for a in run}   # いまのかたまりの始まり
out = []
P = lambda s='': (print(s), out.append(s))
P(f'■ 動画の出来（②3秒まで見た割合・③見た人が押す割合）｜昨日 {D}・直近3日 {R3[0][5:]}〜{R3[-1][5:]}・前7日 {P7[0][5:]}〜{P7[-1][5:]}（Meta・カタログは動画でないので除く）')
P('  目安: ③ 見た人が押す割合 8%（4〜12月の新しい動画 131本の真ん中・夏の売れ筋は 12〜19%）。② は同じ商品のほかの動画・同じ広告の前とだけ比べる。続ける・止めるは 1人呼ぶ値段と倍率で決める')
# 店全体（同じ広告どうし）の動き
both = [a for a in run if S(a, P7)[3] > 0 and S(a, R3)[3] > 0]
TR3 = [sum(S(a, R3)[i] for a in both) for i in range(5)]; TP7 = [sum(S(a, P7)[i] for a in both) for i in range(5)]
g2 = (TR3[3] / TR3[1]) / (TP7[3] / TP7[1]); g3 = (TR3[2] / TR3[3]) / (TP7[2] / TP7[3])
P(f'  店全体（同じ広告 {len(both)}本どうし・直近3日 ÷ 前7日）: ② ×{g2:.2f}・③ ×{g3:.2f}・クリック率 ×{g2*g3:.2f}。±5% を超えて動いたら、広告ごとの比からこの分を差し引いて見る')
P()
P('  ▼ 出して7日以内の動画（最初の2日を目安と比べる）')
NEWS = [a for a in run if start[a] >= day(6) and start[a] > FIRST_CSV]
if not NEWS: P('    なし')
for a in NEWS:
    ds = RUNS[a][-1][:2]
    s = S(a, ds); camp, aset, ad = NAME[a]
    if s[1] == 0 or s[3] == 0: continue
    p2, p3 = s[3] / s[1], (s[2] / s[3] if s[3] else 0)
    fix = '③ は目安（8%）の上' if p3 >= .08 else '③ が目安（8%）の下＝次の動画は中身（押したくなる理由）を直す'
    sib = [b for b in run if b != a and NAME[b][0] == camp and S(b, ds)[3] > 0]
    if sib:
        o = [sum(S(b, ds)[i] for b in sib) for i in range(5)]; o2 = o[3] / o[1]
        e = 2 * math.sqrt((1 - p2) / s[3] + (1 - o2) / o[3])
        fix += '・② は同じ日のほかの広告より ' + ('高い' if p2 / o2 - 1 > e else '低い（出だしが弱い）' if 1 - p2 / o2 > e else 'ほぼ同じ') + f'（×{p2/o2:.2f}）'
    P(f'    {camp}｜{aset}｜広告{ad}（{start[a][5:]}〜・{len(ds)}日{"・同じ広告の出し直し" if len(RUNS[a]) > 1 else ""}）: {fm(s)} → {fix}')
    if len(RUNS[a]) > 1:
        pr = RUNS[a][-2]; P(f'      同じ広告の前のかたまり（{pr[0][5:]}〜{pr[-1][5:]}）の最初の7日: {fm(S(a, pr[:7]))}')
    # 同じキャンペーンのほかの広告（同じ日）
    for b in run:
        if b != a and NAME[b][0] == camp and S(b, ds)[3] > 0: P(f'      同じ日の {NAME[b][1]}｜広告{NAME[b][2]}: {fm(S(b, ds))}')
P()
DROP2, DROP3 = [], []
P('  ▼ 走っている動画（直近3日 ÷ 前7日。†＝ぶれ（±2σ）の外。店全体の分を差し引いた値も並べる）')
for a in run:
    if a in NEWS: continue
    camp, aset, ad = NAME[a]
    r3, p7 = S(a, R3), S(a, P7)
    line = f'    {camp}｜{aset}｜広告{ad}: 直近3日 {fm(r3)}'
    if p7[3] > 0 and r3[3] > 0 and p7[2] > 0 and r3[2] > 0:
        x2, e2 = ratio(r3, p7, 2); x3, e3 = ratio(r3, p7, 3)
        m2 = '†' if abs(x2 / g2 - 1) > e2 and abs(x2 - 1) > e2 else ''
        m3 = '†' if abs(x3 / g3 - 1) > e3 and abs(x3 - 1) > e3 else ''
        line += f'｜前7日比 ② ×{x2:.2f}{m2}（差し引き ×{x2/g2:.2f}・ぶれ ±{e2:.0%}）③ ×{x3:.2f}{m3}（×{x3/g3:.2f}・±{e3:.0%}）'
    P(line)
    st = RUNS[a][0]
    if first[a] > FIRST_CSV:
        f7 = S(a, st[:7]); P(f'      出した最初の7日（{st[0][5:]}〜）: {fm(f7)}')
        if f7[3] > 0 and f7[2] > 0 and r3[3] > 0 and r3[2] > 0:
            y2, h2 = ratio(r3, f7, 2); y3, h3 = ratio(r3, f7, 3)
            if y2 < 0.9 and 1 - y2 > h2: DROP2.append(f'{camp}｜{aset}｜広告{ad} ×{y2:.2f}')
            if y3 < 0.9 and 1 - y3 > h3: DROP3.append(f'{camp}｜{aset}｜広告{ad} ×{y3:.2f}')
    else:
        P(f'      出したのは {FIRST_CSV[5:]} より前（最初の7日はこの表に無い）')
P()
P('  ▼ まとめ: 出した最初の7日と比べて、直近3日が1割以上・ぶれの外で落ちた広告（長い目の落ち込み。足す動画でどこを変えるかの手がかり）')
P('    ② 出だしで止まってもらえなくなった: ' + ('・'.join(DROP2) or 'なし'))
P('    ③ 見た人が押さなくなった: ' + ('・'.join(DROP3) or 'なし'))
P('    （月をまたぐと時期・相場の分も混ざる。店全体の分は差し引いていない）')
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out) + '\n') if len(sys.argv) > 2 else None
