# -*- coding: utf-8 -*-
"""倍率が動いたとき「どれが原因か」を決まった順で当てはめて、似た原因のときの答え（早見表）を出す（2026-12-23 ユーザー
「似たような原因の時にはこれなんじゃないですかっていうのを出せるようにしといて」）。

使い方: python3 scripts/cause_check.py <終日のそろった日> [保存先.txt]
入力: data/daily の daily_sales・daily_ad・daily_ad_video・daily_order_bands・daily_sessions_hour（全部終日・実測だけ）
分け方: 倍率 ＝ 1注文の粗利 × 押した100人の注文(CVR) × 1,000回で押す人(CTR) ÷ 見せる値段(CPM)
比べ方: 平日は平日と・土日祝は土日祝と（直前28日の同じ種類の日。12/14 の Meta の障害の日は除く）
途中の日（今日）は使わない。"""
import csv, re, sys, math, collections, datetime, statistics as st
R = __file__.rsplit('/scripts/', 1)[0] + '/'
D = sys.argv[1]; SAVE = sys.argv[2] if len(sys.argv) > 2 else None
HOL = {'2026-10-12', '2026-11-03', '2026-11-23', '2027-01-01', '2027-01-02', '2027-01-03', '2027-01-11'}; DROP = {'2026-12-14'}
out = []; P = out.append
NET = collections.Counter(); AD = collections.Counter(); IM = collections.Counter(); CK = collections.Counter(); OD = {}
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv')): NET[r['date']] += int(r['gross']) - int(r['disc'])
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')): AD[r['date']] += float(r['cost'])
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv')): IM[r['date']] += int(r['imp'] or 0); CK[r['date']] += int(r['link_clicks'] or 0)
for r in csv.DictReader(open(R + 'data/daily/daily_order_bands.csv')): OD[r['date']] = int(r['orders'])
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
CO = collections.Counter(); PQ = collections.Counter(); PA = collections.Counter()
for n in g['S']:
    for r in g['series'](n):
        CO[r['date']] += r['cost'] or 0; PQ[(r['date'], n)] += r['qty'] or 0; PA[(r['date'], n)] += r['ad'] or 0 if 'ad' in r else 0
for d in (D,): assert d in OD and AD[d] and IM[d], f'{d} の終日の数字が data/daily にそろっていない（先に append する）'
day = lambda d, k: (datetime.date.fromisoformat(d) - datetime.timedelta(k)).isoformat()
off = lambda d: datetime.date.fromisoformat(d).weekday() >= 5 or d in HOL
kind = lambda d: '土日祝' if off(d) else '平日'
ok = lambda d: d in OD and AD[d] and IM[d] and d not in DROP
WD = '月火水木金土日'; lab = lambda d: f"{int(d[5:7])}/{int(d[8:])}（{WD[datetime.date.fromisoformat(d).weekday()]}{'・祝' if d in HOL else ''}）"
def F(ds):
    ad = sum(AD[d] for d in ds); gp = sum(NET[d] - CO[d] for d in ds); o = sum(OD[d] for d in ds); k = sum(CK[d] for d in ds); i = sum(IM[d] for d in ds)
    return dict(n=len(ds), ad=ad / len(ds), o=o / len(ds), profit=(gp - ad) / len(ds), ratio=gp / ad, gp1=gp / o, cvr=100 * o / k, ctr=1000 * k / i, cpm=1000 * ad / i, cpc=ad / k)
FACT = [('cpm', '見せる値段（CPM）', -1, '{:,.0f}円'), ('ctr', '1,000回で押す人（CTR）', 1, '{:.1f}人'), ('cvr', '押した100人の注文（CVR）', 1, '{:.2f}件'), ('gp1', '1注文の粗利', 1, '{:,.0f}円')]
def base_of(d0, kd): return [x for x in (day(d0, k) for k in range(1, 29)) if ok(x) and kind(x) == kd]
def compare(ds, bases):
    """ds の各日を bases[種類] と比べた要素ごとの log の比の平均（広告費で重みづけ）と、日ごとのぶれから見た大きさ"""
    B = {k: F(v) for k, v in bases.items()}; w = sum(AD[d] for d in ds); res = {}
    for key, _, s, _ in FACT:
        m = sum(AD[d] * s * math.log(F([d])[key] / B[kind(d)][key]) for d in ds) / w
        dev = [s * math.log(F([x])[key] / B[k][key]) for k, v in bases.items() for x in v]
        res[key] = (m, m / (st.pstdev(dev) / math.sqrt(len(ds))))
    dev = [math.log(F([x])['ratio'] / B[k]['ratio']) for k, v in bases.items() for x in v]
    tot = sum(AD[d] * math.log(F([d])['ratio'] / B[kind(d)]['ratio']) for d in ds) / w
    assert abs(tot - sum(v[0] for v in res.values())) < 1e-9
    return res, tot, tot / (st.pstdev(dev) / math.sqrt(len(ds)))
size = lambda z: 'ふつうの上下' if abs(z) <= 1 else ('端（偶然でも起きる）' if abs(z) <= 2 else '偶然では起きにくい')
ANS = {  # 早見表（CLAUDE.md「原因の早見表」・ページと同じ中身）
 'cpm': ('広告の相場が上がった（CPM）', '待つ。設定・絞り込み・予算の上げ下げでは下がらない。1人呼ぶ値段の3日平均が95円以下＋カート率5%台になったら、7日1.5以上の商品を2割ずつ上げる。待つ間に新商品を出す'),
 'ctr': ('広告が押されなくなった（CTR）', '動画と商品の問題。落ちた広告を探して新しい動画を1本（出だしが落ちた→最初の3秒／見た人が押さない→中身）。全部の広告で同時なら相場の側＝待つ'),
 'cvr': ('来た人が買わなかった（CVR）', '下の「どこで・いつ」を見る。1日だけ・全商品→何もしない。1つの商品だけ→その商品のページ・在庫・値段。夜だけ→モールのセールの疑い（12/29 朝に決める）'),
 'gp1': ('まとめ買いが少なかった（1注文の粗利）', '何もしない。1日の中では大きくぶれる。1週間続いたら商品の顔ぶれ（1人が2個使う商品が減った）を見る')}
def show(title, ds, bases, basename):
    b = {k: F(v) for k, v in bases.items()}; x = F(ds); res, tot, z = compare(ds, bases)
    kinds = sorted({kind(d) for d in ds}); br = math.exp(math.log(x['ratio']) - tot)
    P(f"■ {title}｜倍率 {x['ratio']:.2f}（{basename}なら {br:.2f}）→ {size(z)}｜利益 {x['profit']:+,.0f}円/日・注文 {x['o']:.0f}件/日")
    for key, nm, s, f in FACT:
        m, zz = res[key]
        P(f"   {nm}: {f.format(x[key])}（{'・'.join(k + ' ' + f.format(b[k][key]) for k in kinds)}）→ 倍率を ×{math.exp(m):.2f}｜{size(zz)}")
    if tot < 0:
        w = min(res, key=lambda k: res[k][0]); share = res[w][0] / sum(v[0] for v in res.values() if v[0] < 0)
        if abs(z) <= 1: P(f"   → ふつうの上下の中。理由を探さなくてよい（いちばん下げたのは {ANS[w][0]}）")
        else: P(f"   → たぶんこれ: **{ANS[w][0]}**（下げた分の {share:.0%}）\n     やること: {ANS[w][1]}")
        return w, z
    P('   → 比べる日より良い（または同じ）'); return None, z
b1 = {kind(D): base_of(D, kind(D))}
w1, z1 = show(f"昨日 {lab(D)}", [D], b1, f"直前28日の{kind(D)}")
D3 = [day(D, k) for k in (2, 1, 0) if ok(day(D, k))]
w3, z3 = show(f"直近3日 {lab(D3[0])}〜{lab(D3[-1])}", D3, {k: base_of(D3[0], k) for k in {kind(d) for d in D3}}, '直前28日の同じ種類の日')
D7 = [day(D, k) for k in range(6, -1, -1) if ok(day(D, k))]; REF = [f'2026-11-{x:02d}' for x in range(6, 13)]
wl, zl = show(f"長い目: 直近7日 {lab(D7[0])}〜{lab(D7[-1])}", D7, {k: [d for d in REF if kind(d) == k] for k in {kind(d) for d in D7}}, 'もうかっていた 11/6〜12')
x, r = F(D7), F(REF); P(f"   人数: 広告費 {r['ad']:,.0f} → {x['ad']:,.0f}円/日・注文 {r['o']:.0f} → {x['o']:.0f}件/日（広告費を減らした分だけ注文も減る）")
# ---- 前が土日祝なら
prev = day(D, 1)
if kind(D) == '平日' and kind(prev) == '土日祝': P(f"■ 注意: 前日 {lab(prev)} は土日祝。倍率は土日祝が平日より約1割高いのがふつう＝前日より落ちて見えても「平日に戻っただけ」のことが多い")
# ---- いつ（時間帯）: 来た人の買う割合
V = collections.defaultdict(lambda: [0, 0, 0, 0])
for q in csv.DictReader(open(R + 'data/daily/daily_sessions_hour.csv')):
    for j, k in enumerate(('visits', 'cart', 'checkout', 'buy')): V[(q['date'], int(q['hour']))][j] += int(q[k])
has = {d for d, _ in V}
def T(ds, hs): return [sum(V[(d, h)][j] for d in ds for h in hs) for j in range(4)]
def le(k, m): return sum(math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(k + 1))
if D in has:
    P(f"■ いつ・どこで（来た100人の購入。{kind(D)}どうし・直前28日と比べて）")
    BL = [('朝 0〜8時台', range(9)), ('午前 9〜11時台', range(9, 12)), ('昼〜夕方 12〜19時台', range(12, 20)), ('夜 20〜23時台', range(20, 24)), ('1日', range(24))]; low = []
    bd = [d for d in base_of(D, kind(D)) if d in has]
    for nm, hs in BL:
        a, c = T([D], hs), T(bd, hs); m = a[0] * c[3] / c[0]; p = le(a[3], m)
        P(f"   {nm}: {100 * a[3] / a[0]:.2f}%（ふだん {100 * c[3] / c[0]:.2f}%）・{a[3]}件 ↔ 見込み {m:.1f}件（この数以下 {p:.0%}）・カートに入れる {100 * a[1] / a[0]:.1f}%（{100 * c[1] / c[0]:.1f}%）")
        if p < .05 and nm != '1日': low.append(nm)
    a, c = T([D], range(24)), T(bd, range(24))
    s1, s2 = (a[1] / a[0]) / (c[1] / c[0]), (a[3] / max(a[1], 1)) / (c[3] / c[1])
    P(f"   どの段か: カートに入れる所 ×{s1:.2f}・カートのあと ×{s2:.2f} → " + ('目立つ段はない' if min(s1, s2) > .9 else ('カートの手前（買う気の薄い人・比べて帰った）' if s1 <= s2 else 'カートのあと（決済・合計金額。カードの注文が3時間以上0件でないかも見る）')))
    N = [d for d in (day(D, k) for k in range(5, -1, -1)) if d in has]; pre = [d for d in (day(D, k) for k in range(6, 45)) if d in has and d < '2026-12-17']
    a, c = T(N, range(20, 24)), T(pre, range(20, 24))
    if c[0]:
        m = a[0] * c[3] / c[0]; P(f"   夜20〜23時台の直近{len(N)}日: {100 * a[3] / a[0]:.2f}%（12/16 までのふだん {100 * c[3] / c[0]:.2f}%）・{a[3]}件 ↔ 見込み {m:.1f}件（{le(a[3], m):.1%}）")
    P(f"   → 特に低い時間: {'・'.join(low) if low else 'なし'}")
    if c[0] and le(a[3], m) < .01: P('   → 夜だけ低い日が続いている。モールのセールで比べられている疑い（12/29 朝に決める）')
# ---- どの商品か（直近3日・押した人の代わりに広告費あたりの個数で見る）
P('■ どの商品か（直近3日の個数 ↔ 直前28日の同じ種類の日の「広告費あたりの個数」からの見込み）')
pad = collections.Counter(); unk = set()
def nm_(c):
    c = re.sub(r'\s*[vV]\d+(-\d+)?$', '', g['_camp'](c).strip()); inv = {v: k for k, v in g['CAMP'].items()}
    return inv.get(c, c)
for q in csv.DictReader(open(R + 'data/daily/daily_ad.csv')):
    n = nm_(q['campaign'])
    pad[(q['date'], n)] += float(q['cost'])
few = []; tm = tq = 0
for n in {n for (d, n) in pad if d in D3}:
    a3 = sum(pad[(d, n)] for d in D3)
    if a3 < 3000: continue
    m = q3 = 0; good = True
    for d in D3:
        bb = base_of(D3[0], kind(d)); ba = sum(pad[(x, n)] for x in bb); bq = sum(PQ[(x, n)] for x in bb if pad[(x, n)] > 0)
        if ba < 15000: good = False; break
        m += pad[(d, n)] * bq / ba
    if not good or m < 2: continue
    q3 = sum(PQ[(d, n)] for d in D3); tm += m; tq += q3; z = (q3 - m) / math.sqrt(1.6 * m)
    few.append((z, n, q3, m))
few.sort()
bad = [f for f in few if f[0] < -1.5]; good_ = [f for f in few if f[0] > 1.5]
P(f"   少ない: {'・'.join(f'{n} {q:.0f}個（見込み {m:.0f}）' for _, n, q, m in bad) or 'なし'}\n   多い: {'・'.join(f'{n} {q:.0f}個（{m:.0f}）' for _, n, q, m in good_) or 'なし'}\n   全部: {tq:.0f}個 ↔ 見込み {tm:.0f}個（{len(few)}商品）")
if few:
    zt = (tq - tm) / math.sqrt(1.6 * tm)
    if zt > -1: P('   → 全体はふつう。' + ('少ない商品は、7日の倍率で毎朝の一覧どおりに' if bad else '商品ごとに見ることはない'))
    elif len(bad) != 1 or (bad[0][3] - bad[0][2]) / (tm - tq) < .5: P('   → 1つの商品の問題ではなく、お店全体（来た人・時期）の側。ページの直しは探さない')
    else: P(f'   → {bad[0][1]} が目立つ（足りない分の {min(1, (bad[0][3] - bad[0][2]) / (tm - tq)):.0%}）。その商品のページ・在庫・値段を1回だけ確かめる')
t = '\n'.join(out); print(t)
if SAVE: open(SAVE, 'w', encoding='utf-8').write(t + '\n')
