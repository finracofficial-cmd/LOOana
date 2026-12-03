# -*- coding: utf-8 -*-
"""12/04: 予算を上げた・下げたあと、そのキャンペーンのクリック1回の値段（CPM・クリック率）がどう動いたか。
予算は data/budget-snapshots.csv（その日の最終の日予算＝翌日 00時台の記録。キャンペーンの広告セットを足す。途中の記録〔a・b…〕は使わない）。
変えた日 d: その日の最終の日予算が前の日の ±10% 以上。比べるのは「d と d+1 の2日」÷「d−3〜d−1 の3日」。同じ日の店のほかのキャンペーンの動きで割る。
対象: 7/19〜12/03・出して8日目以降・前の3日とも配信あり・前の3日の広告費 5,000円/日以上・d+1 にさらに予算を変えていない。
入力: budget-snapshots.csv・cpc_history_1204.py と同じキャンペーン日別（Meta）"""
import csv, json, re, collections, datetime as dt, statistics as st
R = '/home/user/LOOana/'; W = R + 'scripts/daily/ic1204/cpc/'
D = dt.date.fromisoformat; sh = lambda d, k: (D(d) + dt.timedelta(k)).isoformat(); z = lambda x: 0.0 if x in ('null', '') else float(x)
def table(f):
    s = json.load(open(f))['data']['data'].split('\n'); n0 = int(re.match(r'\[(\d+)\]', s[0]).group(1)); rows = [l.strip() for l in s[1:] if l.strip()]; assert len(rows) == n0; return rows
C = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for l in table(R + 'scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json'):
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1); v = C[(camp, d)]; v[0] += z(c); v[1] += z(i); v[2] += z(k)
for f_, keep in (('scripts/daily/o1202/meta_camp_1201_1202_raw.txt', ('2026-12-01',)), ('scripts/daily/o1203/meta_camp_1202_1203_raw.txt', ('2026-12-02', '2026-12-03'))):
    for l in open(R + f_, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        head, c, i, k, lpv, atc, pu = l.strip().rsplit(',', 6); d, camp = head.split(',', 1)
        if d in keep: v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += float(k)
camps = sorted({c for c, _ in C}); FIRST = {}
for c in camps:
    ds = sorted(d for (cc, d), v in C.items() if cc == c and v[0] >= 1000)
    if ds: FIRST[c] = ds[0]
SN = collections.defaultdict(lambda: collections.defaultdict(int))
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv')):
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', r['snapshot_date']): SN[r['snapshot_date']][r['campaign']] += int(r['daily_budget'])
def bud(c, d):   # d の最終の日予算
    n = sh(d, 1); return SN[n].get(c) if n in SN else None
def cagg(keys):
    t = [0.0, 0.0, 0.0]
    for k in keys:
        v = C.get(k)
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
out = []
def P(x=''): print(x); out.append(x)
ev = []
days = sorted({d for _, d in C if '2026-07-19' <= d <= '2026-12-02'})
for c in camps:
    if c not in FIRST or 'カタログ' in c: continue
    for d in days:
        b1, b0 = bud(c, d), bud(c, sh(d, -1))
        if not b1 or not b0 or abs(b1 / b0 - 1) < 0.10: continue
        if (D(d) - D(FIRST[c])).days + 1 < 8: continue
        b2 = bud(c, sh(d, 1))
        if b2 is None or b2 != b1: continue                       # 次の日にまた変えた
        if bud(c, sh(d, -2)) not in (b0, None) or bud(c, sh(d, -3)) not in (b0, None): pass
        pre = [C.get((c, sh(d, -k))) for k in (1, 2, 3)]; post = [C.get((c, sh(d, k))) for k in (0, 1)]
        if any(x is None or x[2] < 10 for x in pre + post): continue
        a = cagg([(c, sh(d, -k)) for k in (1, 2, 3)]); b = cagg([(c, sh(d, k)) for k in (0, 1)])
        if a[0] / 3 < 5000: continue
        o0 = cagg([(o, sh(d, -k)) for o in camps if o != c for k in (1, 2, 3)]); o1 = cagg([(o, sh(d, k)) for o in camps if o != c for k in (0, 1)])
        mcpm = (o1[0] / o1[1]) / (o0[0] / o0[1]); mctr = (o1[2] / o1[1]) / (o0[2] / o0[1])
        ev.append(dict(c=c, d=d, r=b1 / b0, sp=(b[0] / 2) / (a[0] / 3), imp=(b[1] / 2) / (a[1] / 3), clk=(b[2] / 2) / (a[2] / 3), cpm=((b[0] / b[1]) / (a[0] / a[1])) / mcpm, ctr=((b[2] / b[1]) / (a[2] / a[1])) / mctr, raw_cpc=(b[0] / b[2]) / (a[0] / a[2])))
P(f"■ 予算を変えた {len(ev)}件（7/19〜12/02）: 変えた日とその翌日 ÷ 前の3日。CPM・クリック率・クリック1回は、同じ日の店のほかのキャンペーンの動きで割った値（中央値）")
for lab, lo, hi in (('下げた −20% より大きく', 0, 0.80), ('下げた −20〜−10%', 0.80, 0.9001), ('上げた +10〜+20%', 1.0999, 1.2001), ('上げた +20〜+35%', 1.2001, 1.35), ('上げた +35% より大きく', 1.35, 99)):
    v = [e for e in ev if lo <= e['r'] < hi]
    if len(v) < 4: P(f"  {lab}: {len(v)}件（少ない）"); continue
    med = lambda k: st.median(e[k] for e in v)
    P(f"  {lab}（{len(v)}件・予算 ×{med('r'):.2f}）: 広告費 ×{med('sp'):.2f}・表示 ×{med('imp'):.2f}・クリック ×{med('clk'):.2f}｜CPM ×{med('cpm'):.2f}・クリック率 ×{med('ctr'):.2f}・クリック1回 ×{st.median(e['cpm']/e['ctr'] for e in v):.2f}（クリック1回が上がった {sum(1 for e in v if e['cpm']/e['ctr'] > 1)}件）")
up = [e for e in ev if e['r'] >= 1.0999]; dn = [e for e in ev if e['r'] <= 0.9001]
P(f"  上げた全部 {len(up)}件: クリック1回 ×{st.median(e['cpm']/e['ctr'] for e in up):.2f}（上がった {sum(1 for e in up if e['cpm']/e['ctr'] > 1)}件）｜下げた全部 {len(dn)}件: ×{st.median(e['cpm']/e['ctr'] for e in dn):.2f}（下がった {sum(1 for e in dn if e['cpm']/e['ctr'] < 1)}件）")
P('  直近の上げ（11/1 以降）: ' + '・'.join(f"{e['d'][5:]} {e['c']} 予算×{e['r']:.2f}→表示×{e['imp']:.2f}・クリック×{e['clk']:.2f}・クリック1回×{e['cpm']/e['ctr']:.2f}" for e in up if e['d'] >= '2026-11-01'))
open(W + 'raise_cpc_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
