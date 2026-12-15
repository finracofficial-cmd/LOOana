# -*- coding: utf-8 -*-
"""impact_1215 の続き: 「novale が出したから」か「LOOTY の商品が古くなったから」かを分ける。
(1) 前の流れ: 同じ商品で、novale の公開の前28〜15日 → 前14〜1日 でも同じだけ上がっていたか
(2) 偽の日付: novale が出していない時期・商品で、同じ「出してからの日数」の日を区切りにしたらどうか
どちらも対照（同じ時期の LOOTY のほかの広告）で割る。
使い方: python3 -I placebo_1215.py <novale products_p1.json> <out.txt>
"""
import csv, json, sys, datetime, collections, math, statistics as st, re, importlib.util
R = '/home/user/LOOana/'
spec = importlib.util.spec_from_file_location('imp', R + 'scripts/daily/ic1215/novale/impact_1215.py')
src = open(R + 'scripts/daily/ic1215/novale/impact_1215.py', encoding='utf-8').read()
ITEMS = eval(re.search(r'ITEMS = (\[.*?\])\nD = ', src, re.S).group(1))
N = {p['handle']: p for p in json.load(open(sys.argv[1], encoding='utf-8'))['products']}
D = lambda s: datetime.date.fromisoformat(s[:10]); td = lambda n: datetime.timedelta(days=n)
AD = collections.defaultdict(lambda: [0.0, 0, 0])
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    a = AD[(r['date'], r['campaign'])]; a[0] += float(r['cost']); a[1] += int(float(r['imp'])); a[2] += int(float(r['link_clicks']))
LAST = max(d for d, _ in AD); CAMPS = sorted({c for _, c in AD if not c.startswith('カタログ')})
grp = lambda c: re.sub(r'\s*[vV]\d+$', '', c).rstrip('2２').strip()
GROUPS = collections.defaultdict(set)
for c in CAMPS: GROUPS[grp(c)].add(c)
nov_launch = {}                                   # LOOTY のグループ → novale の公開日
for h, pre, _ in ITEMS:
    for g in GROUPS:
        if g.startswith(pre) or pre.startswith(g): nov_launch[g] = D(N[h]['published_at'])
first = {g: D(min(d for (d, c) in AD if c in cs and AD[(d, c)][0] > 0)) for g, cs in GROUPS.items()}
def agg(days, camps):
    x = [0.0, 0, 0]
    for (d, c), v in AD.items():
        if d in days and c in camps: x[0] += v[0]; x[1] += v[1]; x[2] += v[2]
    return x
def rr(g, T, lo=-14, hi=14):
    """T を区切りに [T+lo, T) ↔ [T, T+hi) の 1人呼ぶ値段・見せる値段の変化を、対照で割る"""
    bef = {(T + td(i)).isoformat() for i in range(lo, 0)}; aft = {(T + td(i)).isoformat() for i in range(0, hi) if (T + td(i)).isoformat() <= LAST}
    if len(aft) < 7: return None
    excl = {gg for gg, L in nov_launch.items() if abs((L - T).days) <= 14} | {g}
    ctrl = {c for gg, cs in GROUPS.items() if gg not in excl for c in cs}
    pb, pa, cb, ca = agg(bef, GROUPS[g]), agg(aft, GROUPS[g]), agg(bef, ctrl), agg(aft, ctrl)
    if min(pb[2], pa[2]) < 200 or min(pb[0], pa[0]) < 30000: return None
    cpc = lambda x: x[0] / x[2]; cpm = lambda x: x[0] / x[1] * 1000
    return (cpc(pa) / cpc(pb)) / (cpc(ca) / cpc(cb)), (cpm(pa) / cpm(pb)) / (cpm(ca) / cpm(cb))
out = []
# 本番（novale の公開日）と、前の流れ
real, pre_tr, ages = [], [], []
for g, L in sorted(nov_launch.items(), key=lambda kv: kv[1]):
    a = rr(g, L); b = rr(g, L - td(14))
    age = (L - first[g]).days
    if a: real.append(a); ages.append(age)
    if a and b: pre_tr.append((g, a, b))
    out.append(f"{g}｜novale {L}・LOOTY の最初の広告 {first[g]}（{age}日目）｜公開の前後 1人 ×{a[0]:.2f}・見せる値段 ×{a[1]:.2f}" if a else f"{g}｜novale {L}｜比べない") if a else None
    if a: out[-1] += (f"｜その前の2週 1人 ×{b[0]:.2f}・見せる値段 ×{b[1]:.2f}" if b else "｜その前の2週は比べない")
gm = lambda v: math.exp(st.mean(math.log(x) for x in v))
out.append('')
out.append(f"(1) novale の公開の前後: {len(real)}商品・1人呼ぶ値段 幾何平均 ×{gm([x[0] for x in real]):.3f}（上がった {sum(1 for x in real if x[0] > 1)}本）・見せる値段 ×{gm([x[1] for x in real]):.3f}")
out.append(f"    同じ商品の、その2週前の前後: {len(pre_tr)}商品・1人呼ぶ値段 ×{gm([x[2][0] for x in pre_tr]):.3f}（上がった {sum(1 for x in pre_tr if x[2][0] > 1)}本）・見せる値段 ×{gm([x[2][1] for x in pre_tr]):.3f}"
           f"｜この {len(pre_tr)}商品の公開の前後 ×{gm([x[1][0] for x in pre_tr]):.3f}・×{gm([x[1][1] for x in pre_tr]):.3f}")
# 偽の日付: novale が出していない時期。同じ「最初の広告から何日目」で区切る
plac = []
for g in GROUPS:
    L = nov_launch.get(g)
    for age in ages:
        T = first[g] + td(age)
        if L and T + td(14) > L - td(0): continue     # novale の公開に重なる窓は使わない
        if T - td(14) < first[g]: continue
        x = rr(g, T)
        if x: plac.append((g, age, x))
out.append(f"(2) 偽の日付（novale が出す前・出していない商品・同じ日数目）: {len(plac)}回（{len({p[0] for p in plac})}商品）・1人呼ぶ値段 ×{gm([p[2][0] for p in plac]):.3f}（上がった {sum(1 for p in plac if p[2][0] > 1)}回）・見せる値段 ×{gm([p[2][1] for p in plac]):.3f}")
# 本番の各商品の比が、偽の日付の分布のどこにあるか
pv = sorted(p[2][0] for p in plac)
if pv:
    above = sum(1 for x in pv if x >= gm([x[0] for x in real]))
    out.append(f"    偽の日付の 1人呼ぶ値段の比のうち、本番の幾何平均（×{gm([x[0] for x in real]):.3f}）以上は {above}/{len(pv)}")
    # 本番の平均を、偽の日付から同じ本数を引いて作った平均と比べる（並べ替えの検定・決まった種で）
    import random; random.seed(1215); k = len(real); target = gm([x[0] for x in real]); cnt = 0; B = 20000
    for _ in range(B):
        s = random.sample(pv, k) if len(pv) >= k else [random.choice(pv) for _ in range(k)]
        if gm(s) >= target: cnt += 1
    out.append(f"    偽の日付から {k}本ずつ選んで平均を作ると、本番以上になる割合 {cnt / B:.1%}（{B}回）")
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(o for o in out if o is not None) + '\n'); print('\n'.join(o for o in out if o is not None))
# 見せる値段でも同じ並べ替えの検定
pm = [p[2][1] for p in plac]; target2 = gm([x[1] for x in real]); cnt2 = 0
random.seed(1216)
for _ in range(B):
    s = random.sample(pm, k) if len(pm) >= k else [random.choice(pm) for _ in range(k)]
    if gm(s) >= target2: cnt2 += 1
line = f"    見せる値段: 偽の日付から {k}本ずつ選んで平均を作ると、本番（×{target2:.3f}）以上になる割合 {cnt2 / B:.1%}"
# 夏（7〜8月に novale が出した16商品）と秋冬（9月以降の9商品）に分ける
summer = [x for x, a in zip(real, ages)][:0]
open(sys.argv[2], 'a', encoding='utf-8').write(line + '\n'); print(line)
