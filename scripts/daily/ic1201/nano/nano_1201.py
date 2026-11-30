# -*- coding: utf-8 -*-
"""12/01 ユーザー「つまりナノガラス脱毛に打ち手はない？予算下げる？」
data/daily の CSV（verify.py で 10/01〜11/30 カバー済み）と、ナノのキャンペーンの直読（direct_nano_full_0035_raw.json）から。
倍率 ＝（売上 gross − 値引 − 原価）÷ 広告費。原価は 白・緑 757／黒・ピンク 740（daily_variant の cost_group 別）。"""
import csv, json, math, datetime as dt
from collections import defaultdict
D0 = '/home/user/LOOana/'; W = D0 + 'scripts/daily/ic1201/nano/'
N = 'ナノガラス脱毛パッド'; COST = {'白緑': 757, '黒桃': 740}; PRICE = 3980
g = defaultdict(float); disc = defaultdict(float); cogs = defaultdict(float); ad = defaultdict(float)
for r in csv.DictReader(open(D0 + 'data/daily/daily_sales.csv', encoding='utf-8')):
    if r['name'] == N: g[r['date']] += float(r['gross']); disc[r['date']] += float(r['disc'])
for r in csv.DictReader(open(D0 + 'data/daily/daily_variant.csv', encoding='utf-8')):
    if r['name'] == N:
        q = float(r['gross']) / PRICE; assert abs(q - round(q)) < 1e-9; cogs[r['date']] += round(q) * COST[r['cost_group']]
for r in csv.DictReader(open(D0 + 'data/daily/daily_ad.csv', encoding='utf-8')):
    if r['campaign'] == N: ad[r['date']] += float(r['cost'])
days = [(dt.date(2026, 10, 1) + dt.timedelta(d)).isoformat() for d in range(61)]
for d in days:
    vg = sum(float(r['gross']) for r in csv.DictReader(open(D0 + 'data/daily/daily_variant.csv', encoding='utf-8')) if r['name'] == N and r['date'] == d) if d in ('2026-11-30', '2026-11-29') else None
    if vg is not None: assert abs(vg - g[d]) < 1, (d, vg, g[d])
m = lambda ds: (sum(g[d] - disc[d] - cogs[d] for d in ds) / sum(ad[d] for d in ds))
prof = lambda ds: sum(g[d] - disc[d] - cogs[d] - ad[d] for d in ds)
# 照合: 11/30 は 定例（an1201）の 0.5605・利益 -7,596 と同じ
assert abs(m(['2026-11-30']) - 0.5605) < 0.0005 and round(prof(['2026-11-30'])) == -7596
out = []
def P(s=''): print(s); out.append(s)
P('■ ① ナノの週ごと（月〜日・広告費/日・倍率・利益/日）')
wk = dt.date(2026, 9, 28)
while wk <= dt.date(2026, 11, 24):
    ds = [(wk + dt.timedelta(i)).isoformat() for i in range(7)]; ds = [d for d in ds if d in days]
    if len(ds) == 7:
        P(f"  {ds[0][5:]}〜{ds[-1][5:]}: 広告費 {sum(ad[d] for d in ds)/7:,.0f}/日・倍率 {m(ds):.2f}・利益 {prof(ds)/7:+,.0f}/日・個数 {sum(g[d] for d in ds)/PRICE/7:.1f}/日")
    wk += dt.timedelta(7)
d30 = [d for d in days if d >= '2026-11-01']
P(f"  11/1〜30（30日）: 広告費 {sum(ad[d] for d in d30)/30:,.0f}/日・倍率 {m(d30):.2f}・利益 {prof(d30):+,.0f}（{prof(d30)/30:+,.0f}/日）")
P()
P('■ ② 11/4〜30 の日ごとの倍率（1.25 未満に ▼）と、2日続けて 1.25 未満だった回')
dd = [d for d in days if d >= '2026-11-04']
P('  ' + '・'.join(f"{d[8:]} {m([d]):.2f}{'▼' if m([d]) < 1.25 else ''}" for d in dd))
low = [d for d in dd if m([d]) < 1.25]
runs = [(a, b) for a, b in zip(dd, dd[1:]) if m([a]) < 1.25 and m([b]) < 1.25]
P(f"  1.25 未満の日 {len(low)}/{len(dd)}・2日続けて 1.25 未満 {len(runs)}回: " + '・'.join(f"{a[5:]}〜{b[5:]}" for a, b in runs))
nxt = []
for d in low:
    j = dd.index(d)
    if j + 1 < len(dd): nxt.append((d, dd[j+1], m([dd[j+1]])))
P('  1.25 未満の翌日: ' + '・'.join(f"{a[8:]}→{b[8:]} {v:.2f}" for a, b, v in nxt))
P()
P('■ ③ ナノの広告（12/01 00:35 の直読）')
c = json.load(open(W + 'direct_nano_full_0035_raw.json'))['data']['data']['results'][0]
for ag in c['ad_groups']:
    ads = '・'.join(f"{a['name']}（{a['status']}・動画 {a['creative'].get('video_title')}）" for a in ag['ads'])
    P(f"  {ag['name']}｜{ag['status']}｜日予算 {ag['daily_budget']:,}｜開始 {ag['start_date']}｜{ads}")
open(W + 'nano_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
