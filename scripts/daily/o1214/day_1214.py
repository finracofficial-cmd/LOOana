# -*- coding: utf-8 -*-
"""12/15 00時台 定例（12/14 分）。12/14 は Meta の障害の日（13時台〜）。Meta の 12/14 の広告費は 0〜12時台の分と
新しい2本の夜の分しか入っていない（13時台以降は クリックは出ているのに 広告費が 0）。そのため 12/14 の利益は出さない。
ここでは確定している Shopify 側と、両方そろっている 0〜12時台だけを並べる。数字は o1214/*_raw.json と
ic1214/h09/meta_hourly_1123_1214_raw.json（過去の時間別）から読む。原価は w1213.py の表（ast で読む）。"""
import json, ast, re, csv, io, collections, datetime, statistics as st, math
O = 'o1214/'
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
tree = ast.parse(open('w1213.py', encoding='utf-8').read())
for n in tree.body:
    if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', None) in ('COST', 'VARC'):
        globals()[n.targets[0].id] = ast.literal_eval(n.value)
out = []; P = out.append
# ── 1. 12/14 の Shopify（確定）
st14 = json.load(open(O + 'store_1214_raw.json'))['rows'][0]
G, DISC, ITEMS, RET, ORD = int(st14[0]), -int(st14[1]), int(st14[2]), int(st14[3]), int(st14[4])
assert RET == 0
var = json.load(open(O + 'var_1214_raw.json'))['rows']
def unit_cost(p, v):
    if p == 'ナノガラス脱毛パッド': return VARC[p][0] if v in ('ピュアホワイト', 'セージグリーン') else VARC[p][1]
    if p == '壁掛けディスペンサー': return VARC[p][0] if '3本' in v else VARC[p][1]
    if p == 'クリア仕上げガラスクロス': return {'ブラック / 20x30cm': 717, 'グレー / 20x30cm': 836}.get(v, 757)
    return COST[p]
prod = collections.defaultdict(lambda: [0, 0, 0])   # gross, qty, cost
for t, v, g, q in var:
    if not t or int(g) == 0: continue
    p = nm(t); g = int(g); q = int(q)
    price = {'壁掛けディスペンサー': 6980 if '3本' in v else 5980}.get(p)
    prod[p][0] += g; prod[p][1] += q; prod[p][2] += q * unit_cost(p, v)
disc = {nm(r[0]): -int(r[2]) for r in json.load(open(O + 'sales_1214_raw.json'))['rows'] if r[0]}
assert sum(v[0] for v in prod.values()) == G and sum(disc.values()) == DISC
NET = G - DISC; COGS = sum(v[2] for v in prod.values()); GP = NET - COGS
P(f'■ 12/14（月）Shopify（確定）: 注文 {ORD}・売上（値引後）{NET:,}・原価 {COGS:,}・粗利 {GP:,}・個数 {sum(v[1] for v in prod.values())}')
P('  商品ごと（粗利 = 売上 − 値引 − 原価）:')
for p, (g, q, c) in sorted(prod.items(), key=lambda kv: -(kv[1][0] - disc.get(kv[0], 0) - kv[1][2])):
    P(f'    {p}: {q}個・売上 {g - disc.get(p, 0):,}・粗利 {g - disc.get(p, 0) - c:,}')
# ── 2. Meta の 12/14 に入っている分
mh = json.load(open(O + 'meta_hourly_1214_raw.json'))['data']['data'].split('\n')[1:]
H14 = {}
for l in mh:
    c = next(csv.reader(io.StringIO(l.strip()))); h = int(c[0][:2])
    H14[h] = (float(c[1] or 0), float(c[2] or 0), float(c[3] or 0 if c[3] != 'null' else 0))
cost_0_12 = sum(H14[h][0] for h in range(13)); cost_13_ = sum(H14[h][0] for h in range(13, 24) if h in H14)
clk_13_ = sum(H14[h][2] for h in range(13, 24) if h in H14)
adv = json.load(open(O + 'meta_adv_1214_raw.json'))['data']['data'].split('\n')[1:]
adtot = sum(float(next(csv.reader(io.StringIO(l.strip())))[5] or 0) for l in adv if l.strip())
P(f'■ Meta の 12/14: 時間別の広告費 0〜12時台 {cost_0_12:,.0f}・13〜23時台 {cost_13_:,.0f}（クリックは {clk_13_:.0f} 出ている）／広告ごとの合計 {adtot:,.0f}（新しい2本の夜の分を含む）')
P('  → 13時台以降の広告費が入っていない。12/14 の利益・倍率は Meta の数字が入るまで出さない')
# ── 3. 時間別（Shopify の注文・売上 ↔ Meta の広告費）を過去21日と並べる
n = json.load(open(O + 'night_hourly_0010_raw.json'))['data']
SH = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))   # 日 → 時 → [注文, 売上(値引後)]
for r in n['h']['tableData']['rows']:
    t = datetime.datetime.strptime(r['hour'], '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
    SH[t.strftime('%Y-%m-%d')][t.hour][0] += int(r['orders']); SH[t.strftime('%Y-%m-%d')][t.hour][1] += int(r['gross_sales']) + int(r['discounts'])
past = json.load(open('ic1214/h09/meta_hourly_1123_1214_raw.json'))['data']['data'].split('\n')[1:]
MH = collections.defaultdict(dict)
for l in past:
    c = next(csv.reader(io.StringIO(l.strip()))); MH[c[0]][int(c[1][:2])] = float(c[2] or 0)
DAYS = [d for d in sorted(MH) if '2026-11-23' <= d <= '2026-12-13']
assert len(DAYS) == 21 and all(len(MH[d]) >= 23 for d in DAYS), (len(DAYS), [len(MH[d]) for d in DAYS])
def blk(d, a, b): return sum(SH[d][h][0] for h in range(a, b)), sum(SH[d][h][1] for h in range(a, b))
P('■ 時間帯ごとの注文（12/14 ↔ 過去21日 11/23〜12/13 の 最小〜最大・真ん中）')
for a, b, lab in ((0, 13, '0〜12時台'), (13, 19, '13〜18時台（障害の時間）'), (19, 24, '19〜23時台')):
    xs = [blk(d, a, b)[0] for d in DAYS]; x = blk('2026-12-14', a, b)[0]
    P(f'  {lab}: {x}件（{min(xs)}〜{max(xs)}・真ん中 {st.median(xs)}・今日より少ない日 {sum(v < x for v in xs)}/21）')
r12 = []
for d in DAYS: r12.append(blk(d, 0, 13)[1] / sum(MH[d][h] for h in range(13)))
x12 = blk('2026-12-14', 0, 13)[1] / cost_0_12
P(f'■ 0〜12時台の 売上÷広告費（広告費が両方そろっている時間）: 12/14 {x12:.2f}（過去21日 {min(r12):.2f}〜{max(r12):.2f}・真ん中 {st.median(r12):.2f}・今日より低い日 {sum(v < x12 for v in r12)}/21）')
o12 = [blk(d, 0, 13)[0] for d in DAYS]; c12 = [sum(MH[d][h] for h in range(13)) for d in DAYS]
exp = blk('2026-12-14', 0, 13)[0]; per = sum(o12) / sum(c12)
lam = per * cost_0_12; P(f'  0〜12時台の注文 {exp}件・広告費からの見込み {lam:.1f}件')
# ── 4. 広告セットごとの 0〜12時台（12/14）↔ 12/13 終日
hh = json.load(open(O + 'meta_adset_hourly_1214_raw.json'))['data']['data'].split('\n')[1:]
A = collections.defaultdict(lambda: [0, 0, 0])
for l in hh:
    c = next(csv.reader(io.StringIO(l.strip())))
    if int(c[2][:2]) <= 12: A[c[1]][0] += float(c[3] or 0); A[c[1]][1] += float(c[4] or 0) if c[4] != 'null' else 0; A[c[1]][2] += float(c[5]) if c[5] not in ('', 'null') else 0
B13 = collections.defaultdict(lambda: [0, 0, 0])
for l in json.load(open(O + 'meta_adv_1213_raw.json'))['data']['data'].split('\n')[1:]:
    c = next(csv.reader(io.StringIO(l.strip())))
    B13[c[2]][0] += float(c[5] or 0); B13[c[2]][1] += float(c[6]) if c[6] not in ('', 'null') else 0; B13[c[2]][2] += float(c[7]) if c[7] not in ('', 'null') else 0
P('■ 広告セットごと 12/14 0〜12時台（1人呼ぶ値段・クリック率）↔ 12/13 終日')
for k in sorted(A, key=lambda k: -A[k][0]):
    c, i, k2 = A[k]
    if c < 1: continue
    b = B13.get(k)
    s13 = f'{b[0]/b[2]:.0f}円・{b[2]/b[1]:.2%}' if b and b[2] and b[1] else '—'
    P(f'  {k}: 広告費 {c:,.0f}・{k2:.0f}人・1人 {c/k2 if k2 else float("nan"):.0f}円・クリック率 {k2/i if i else float("nan"):.2%} ↔ 12/13 {s13}')
open(O + 'day_1214.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
