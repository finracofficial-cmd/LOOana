# -*- coding: utf-8 -*-
"""12/25 ユーザー「広告に紐づかないけど商品としては売れている場合それを評価したい」
印の無い注文（order_utm_campaign なし）が、その商品の広告を出していた日と出していない日でどれだけ違うか。11/01〜12/24。"""
import json, csv, re, collections, datetime, io, contextlib, math
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1224.py').read(), g)
C2P = {c: p for p, c in g['MAP'].items()}
for p, cs in g['MULTI'].items():
    for c in cs: C2P[c] = p
short = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
A = collections.defaultdict(lambda: collections.defaultdict(float))
for r in csv.DictReader(open('data/daily/daily_ad.csv', encoding='utf-8')): A[C2P.get(r['campaign'], r['campaign'])][r['date']] += float(r['cost'])
D = json.load(open('scripts/daily/ic1225/view/untagged_1101_1224_raw.json'))['data']['n']; assert not D['parseErrors'] and len(D['tableData']['rows']) < 1000
U = collections.defaultdict(lambda: collections.defaultdict(int)); 
for r in D['tableData']['rows']:
    if r['product_title']: U[short(r['product_title'])][r['day'][:10]] += int(r['orders'])
days = [(datetime.date(2026, 11, 1) + datetime.timedelta(i)).isoformat() for i in range(54)]
out = []; P = out.append; T = [0, 0, 0, 0]
P('商品｜広告を出した日: 日数・印なしの注文・1日あたり｜出していない日（止めたあと・前）: 日数・注文・1日あたり')
for n in sorted(U, key=lambda n: -sum(U[n].values())):
    if n not in A or n.startswith('VIP') or n == '優先配送': continue
    on = [d for d in days if A[n].get(d, 0) >= 1000]; last = max(on) if on else ''; off = [d for d in days if A[n].get(d, 0) < 100 and on and d > last]
    a, b = sum(U[n][d] for d in on), sum(U[n][d] for d in off)
    if len(on) >= 5 and len(off) >= 5: T[0] += len(on); T[1] += a; T[2] += len(off); T[3] += b
    if len(on) >= 3: P(f"{n}｜{len(on)}日 {a}件 {a/len(on):.2f}｜" + (f"止めたあと {len(off)}日 {b}件 {b/len(off):.2f}" if off else '出し続けている'))
r1, r2 = T[1] / T[0], T[3] / T[2]
P(f'止めたことのある商品（出した日5日以上・止めたあと5日以上）の合計: 出していた日 {T[0]}日 {T[1]}件＝1商品1日 {r1:.3f}件 ／ 止めたあと {T[2]}日 {T[3]}件＝{r2:.3f}件 → 止めると {r2/r1:.0%} に減る')
open('scripts/daily/ic1225/view/untagged_1225.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
