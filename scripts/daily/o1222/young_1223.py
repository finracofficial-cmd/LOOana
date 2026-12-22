# -*- coding: utf-8 -*-
"""12/23 定例: 出して2週間以内の商品（12/22 に足した見方）。合計・直近2日（12/21＋12/22 の終日）・いちばん良かった1日を除いた数字を並べる。
直近2日の合計の倍率が 1.0 未満なら「先に手を打つ」印。3-A（前日 1.86・通算 1.86・通算の消化 95% 以上）も見る。w1222.py の積み直しを使う"""
import io, contextlib, csv, collections, datetime
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1222.py').read(), g)
WIN, agg, A, ALLD = g['WIN'], g['agg'], g['A'], g['ALLD']
def one(n, days):
    key = 'y' + '_'.join(days); WIN[key] = days; N, DC, Q, K = agg(days, key)
    s, k, a, q = N.get(n, 0), K.get(n, 0), A(days, n), Q.get(n, 0); return q, s, k, a, (s - k) / a if a else 0, s - k - a
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    if len(r['snapshot_date']) == 10: SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
out = []
def P(s): print(s); out.append(s)
P('# ' + __doc__.split('\n')[0])
P('商品（出した日）｜通算 個数・倍率・利益｜直近2日 倍率・利益｜いちばん良い1日を除く 倍率・利益｜前日の倍率｜通算の消化（終日のある日だけ）｜印')
for n, st, kw in [('油膜除去＆撥水ガラスクリーナー', '2026-12-18', '油膜'), ('ソーラー充電式トランクセンサーライト', '2026-12-18', 'ソーラー'), ('高見えレザードアポケット', '2026-12-14', '高見えレザードアポケット'),
                  ('快適マジックインソール', '2026-12-13', '快適マジックインソール'), ('クリアビューレインガードフィルム', '2026-12-19', 'クリアビュー'), ('電動スピンスクラバー', '2026-12-19', '電動スピン'), ('ホットビューラー', '2026-12-21', 'ホットビューラー')]:
    days = [d for d in ALLD if d >= st]; T = one(n, days); two = one(n, days[-2:]); D1 = one(n, days[-1:])
    best = max(days, key=lambda d: one(n, [d])[5]); X = one(n, [d for d in days if d != best])
    full = [d for d in days[1:]]; sp = sum(A([d], n) for d in full); bu = sum(sum(v for (c, a), v in SN[nxt(d)].items() if kw in c) for d in full)
    mk = '先に手を打つ（直近2日 1.0 未満）' if two[4] < 1.0 else '—'
    if D1[4] >= 1.86 and T[4] >= 1.86 and sp / bu >= .95: mk += '・3-A で上げる'
    P(f"{n}（{st[5:]}・{len(days)}日）｜{T[0]}個・{T[4]:.3f}・{T[5]:+,.0f}｜{two[4]:.2f}・{two[5]:+,.0f}｜{X[4]:.2f}・{X[5]:+,.0f}（除いた日 {best[5:]} {one(n,[best])[5]:+,.0f}）｜{D1[4]:.2f}｜{sp/bu:.0%}｜{mk}")
open('scripts/daily/o1222/young_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
