# -*- coding: utf-8 -*-
"""12/14 10時 ユーザー「今日は広告費そもそも少ない？」。0〜9時台の広告費を過去21日の同じ時刻と、その日の日予算（朝の記録＋同じ日の a の行）で比べる。
入力: meta_hourly_1123_1214_raw.json（アカウント×時間）・data/budget-snapshots.csv"""
import json, csv, collections, statistics as st
f = lambda s: 0.0 if s in ('null', '', None) else float(s)
H = collections.defaultdict(lambda: [0.0]*3); F = collections.defaultdict(float)
for l in json.load(open('meta_hourly_1123_1214_raw.json'))['data']['data'].splitlines()[1:]:
    c = l.strip().split(','); d = c[0]; h = int(c[1].strip('"')[:2])
    F[d] += f(c[2])
    if h <= 9:
        for i in range(3): H[d][i] += f(c[2+i])
bud = collections.defaultdict(dict)
for r in csv.DictReader(open('/home/user/LOOana/data/budget-snapshots.csv', encoding='utf-8')):
    bud[r['snapshot_date']][(r['campaign'], r['adset'])] = float(r['daily_budget'])
def B(d):
    t = dict(bud.get(d, {}))
    if d + 'a' in bud: t.update(bud[d + 'a'])
    return sum(t.values())
T = max(H); past = [d for d in sorted(H) if d != T][-21:]
out = []; P = out.append
sh = {d: H[d][0] / B(d) for d in H}; full = {d: F[d] / B(d) for d in past}
P(f"■ 0〜9時台の広告費（{T}・10:0x 取得）: {H[T][0]:,.0f}円｜過去21日 {min(H[d][0] for d in past):,.0f}〜{max(H[d][0] for d in past):,.0f}（中央値 {st.median(H[d][0] for d in past):,.0f}）・今日より少ない日 {sum(H[d][0] < H[T][0] for d in past)}/21")
P(f"  その日の日予算: 今日 {B(T):,.0f}｜過去21日 {min(B(d) for d in past):,.0f}〜{max(B(d) for d in past):,.0f}")
P(f"  日予算に対する割合: 今日 {sh[T]:.1%}｜過去21日 {min(sh[d] for d in past):.1%}〜{max(sh[d] for d in past):.1%}（中央値 {st.median(sh[d] for d in past):.1%}）・今日より低い日 {sum(sh[d] < sh[T] for d in past)}/21")
P(f"  CPM {H[T][0]/H[T][1]*1000:,.0f}（過去21日 中央値 {st.median(H[d][0]/H[d][1]*1000 for d in past):,.0f}）・1人呼ぶ値段 {H[T][0]/H[T][2]:.0f}円（中央値 {st.median(H[d][0]/H[d][2] for d in past):.0f}・範囲 {min(H[d][0]/H[d][2] for d in past):.0f}〜{max(H[d][0]/H[d][2] for d in past):.0f}）")
P(f"  参考: 過去21日の終日の広告費 ÷ その日の日予算 {min(full.values()):.0%}〜{max(full.values()):.0%}（中央値 {st.median(full.values()):.0%}）")
lo = [d for d in past if sh[d] < st.median(sh[x] for x in past)]
P(f"  朝（0〜9時台）の割合が中央値より低かった {len(lo)}日の終日: {min(full[d] for d in lo):.0%}〜{max(full[d] for d in lo):.0%}（中央値 {st.median(full[d] for d in lo):.0%}）")
open('today_h09_1214.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
