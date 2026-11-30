# -*- coding: utf-8 -*-
"""12/01 ユーザー「ナノガラス脱毛はどうした？なぜ昨日売れてない？／マルチクリップあげなくていいの？／
cpmがたかいからクリック値段高い？それはなぜ？コントロール不能？たまたま？後広告費も少なかった？」
入力は全部この folder と o1130 の保存済みの取得結果（手で写した数字なし）。"""
import json, math, re, statistics as st
from collections import defaultdict
H = '/home/user/LOOana/scripts/daily/'
W = H + 'ic1201/why/'
out = []
def p(*a): out.append(' '.join(str(x) for x in a))

def toon(fn):
    d = json.load(open(W + fn))['data']['data']
    lines = d.split('\n')
    hdr = re.match(r'\[\d+\]\{(.*)\}:', lines[0]).group(1).split(',')
    rows = []
    for l in lines[1:]:
        l = l.strip()
        if not l: continue
        v = l.split(',')
        rows.append(dict(zip(hdr, v)))
    return rows
def num(x):
    return 0.0 if x in ('null', '', None) else float(x)
def pois_le(k, lam):
    return sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(int(k) + 1))

# ---------- ① ナノ ----------
meta = {r['date']: r for r in toon('meta_nano_daily_1110_1130_raw.json')}
lp = json.load(open(W + 'shop_nano_lp_1110_1130_raw.json'))
lpd = {r[0]: [int(x) for x in r[1:]] for r in lp['rows']}
od = json.load(open(W + 'shop_nano_orders_1110_1130_raw.json'))
ordd = {r[0]: (int(r[1]), int(r[2]), float(r[3])) for r in od['rows']}
days = sorted(meta)
assert days[0] == '2026-11-10' and days[-1] == '2026-11-30' and len(days) == 21
p('■ ① ナノガラス脱毛パッド 日別（Meta: 広告費・表示・リンククリック／Shopify: 商品ページから入った来訪・カート・注文）')
p('  日付  広告費  CPM  クリック率  クリック  クリック1回  来訪  カート率  注文  注文÷クリック')
for dt in days:
    m = meta[dt]; c = num(m['cost']); im = num(m['impressions']); k = num(m['link_clicks'])
    s, ca, ch, done = lpd[dt]; o, q, g = ordd[dt]
    p(f"  {dt[5:]}  {c:,.0f}  {c/im*1000:,.0f}  {k/im*100:.2f}%  {k:.0f}  {c/k:.0f}円  {s}  {ca/s*100:.1f}%  {o}  {o/k*100:.2f}%")
w7 = [dt for dt in days if '2026-11-23' <= dt <= '2026-11-29']
assert len(w7) == 7
C7 = sum(num(meta[d]['cost']) for d in w7); I7 = sum(num(meta[d]['impressions']) for d in w7)
K7 = sum(num(meta[d]['link_clicks']) for d in w7); O7 = sum(ordd[d][0] for d in w7)
S7 = sum(lpd[d][0] for d in w7); CA7 = sum(lpd[d][1] for d in w7)
m0 = meta['2026-11-30']; c0 = num(m0['cost']); i0 = num(m0['impressions']); k0 = num(m0['link_clicks'])
o0 = ordd['2026-11-30'][0]; s0, ca0 = lpd['2026-11-30'][0], lpd['2026-11-30'][1]
p(f"  11/23〜29 の7日: 広告費 {C7/7:,.0f}/日・CPM {C7/I7*1000:,.0f}・クリック率 {K7/I7*100:.2f}%・クリック1回 {C7/K7:.0f}円・注文÷クリック {O7/K7*100:.2f}%・カート率 {CA7/S7*100:.1f}%・注文 {O7/7:.1f}/日")
# 分け方: 注文 ＝ 広告費 ÷ クリック1回の値段 × 注文÷クリック
exp_same = c0 / (C7 / K7) * (O7 / K7)          # 7日のクリックの値段と買われ方なら
exp_clicks = k0 * (O7 / K7)                     # 実際のクリック数 × 7日の買われ方
p(f"  11/30: 広告費 {c0:,.0f}・CPM {c0/i0*1000:,.0f}（7日比 {c0/i0/(C7/I7):.2f}倍）・クリック率 {k0/i0*100:.2f}%（{(k0/i0)/(K7/I7):.2f}倍）・クリック1回 {c0/k0:.0f}円（{(c0/k0)/(C7/K7):.2f}倍）・クリック {k0:.0f}")
p(f"    同じ広告費を7日のクリックの値段で買えていたら クリック {c0/(C7/K7):.0f}・注文の見込み {exp_same:.1f}件")
p(f"    実際のクリック {k0:.0f} × 7日の注文÷クリック {O7/K7*100:.2f}% ＝ 見込み {exp_clicks:.1f}件 → 実際 {o0}件（{o0}件以下は {pois_le(o0, exp_clicks)*100:.0f}%）")
p(f"    広告費からの見込み（7日の 注文÷広告費）{c0*O7/C7:.1f}件 → {o0}件（{o0}件以下は {pois_le(o0, c0*O7/C7)*100:.0f}%）")
p(f"    商品ページ: 来訪 {s0}・カート {ca0}（{ca0/s0*100:.1f}%｜7日 {CA7/S7*100:.1f}%・見込み {s0*CA7/S7:.1f}・{ca0}以下 {pois_le(ca0, s0*CA7/S7)*100:.1f}%）")
# 21日で注文が3件以下の日
low = [d for d in days if ordd[d][0] <= 5]
p(f"  21日のうち注文 5件以下の日: " + '・'.join(f"{d[5:]} {ordd[d][0]}件" for d in low))
# クリック率の順位
ctrs = sorted((num(meta[d]['link_clicks'])/num(meta[d]['impressions']), d) for d in days)
p(f"  クリック率の低い順: " + '・'.join(f"{d[5:]} {v*100:.2f}%" for v, d in ctrs[:4]))
cpcs = sorted(((num(meta[d]['cost'])/num(meta[d]['link_clicks'])), d) for d in days)
p(f"  クリック1回の高い順: " + '・'.join(f"{d[5:]} {v:.0f}円" for v, d in cpcs[::-1][:4]))

# ---------- ② CPM: 配置・性別×年代 ----------
def seg_table(fn, keyf, label):
    rows = toon(fn)
    agg = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0.0]))
    for r in rows:
        k = keyf(r); dt = r['date']
        a = agg[k][dt]; a[0] += num(r['cost']); a[1] += num(r['impressions']); a[2] += num(r['link_clicks'])
    def win(k, ds):
        c = sum(agg[k][d][0] for d in ds); i = sum(agg[k][d][1] for d in ds); l = sum(agg[k][d][2] for d in ds)
        return c, i, l
    base = [f'2026-11-{x}' for x in range(23, 30)]
    tot_i = {k: win(k, ['2026-11-30'])[1] for k in agg}
    big = sorted([k for k in agg if tot_i[k] >= 1500], key=lambda k: -tot_i[k])
    p(f'■ ② {label}: CPM・クリック1回（11/23〜29 → 11/29 → 11/30）※11/30 の表示 1,500 以上の区分')
    up = 0; n = 0
    num_fix = 0.0; den_fix = 0.0; num_b = 0.0; den_b = 0.0
    for k in big:
        cb, ib, lb = win(k, base); c9, i9, l9 = win(k, ['2026-11-29']); c0_, i0_, l0_ = win(k, ['2026-11-30'])
        if ib == 0 or i9 == 0: continue
        n += 1; up += (c0_/i0_) > (cb/ib)
        # 11/30 の表示の割合でそろえる（CPM ＝ Σ表示×CPM ÷ Σ表示）
        num_fix += i0_ * (cb/ib); den_fix += i0_
        num_b += c0_; den_b += i0_
        cpc = lambda c, l: f"{c/l:.0f}円" if l else '—'
        p(f"  {k}: CPM {cb/ib*1000:,.0f} → {c9/i9*1000:,.0f} → {c0_/i0_*1000:,.0f}（{(c0_/i0_)/(cb/ib):.2f}倍）｜クリック1回 {cpc(cb,lb)} → {cpc(c9,l9)} → {cpc(c0_,l0_)}｜11/30 の表示 {i0_:,.0f}")
    p(f"  CPM が 11/23〜29 より上がった区分: {up}/{n}・11/30 の表示の割合でそろえた CPM {num_fix/den_fix*1000:,.0f} → {num_b/den_b*1000:,.0f}（{(num_b/den_b)/(num_fix/den_fix):.2f}倍）")
seg_table('meta_placement_1118_1130_raw.json', lambda r: f"{r['publisher_platform']}/{r['platform_position']}", '配置')
seg_table('meta_agegender_1118_1130_raw.json', lambda r: f"{r['Gender']} {r['Age']}", '性別×年代')

# ---------- ③ アカウントの CPM: ふだんの範囲 ----------
acct = []
for l in open(H + 'o1130/meta_acct_daily_1004_1130.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    v = l.strip().split(',')
    acct.append((v[0], float(v[1]), float(v[2]), float(v[4])))
A = {d: (c, i, k) for d, c, i, k in acct}
ds = [d for d, *_ in acct]
p('■ ③ アカウント全体の CPM・クリック1回（その日の前の30日の中央値 ×÷ e^2σ の外なら ●）')
flags = []
for d in ds:
    if d < '2026-11-17': continue
    j = ds.index(d); prev = ds[max(0, j-30):j]
    lc = [math.log(A[x][0]/A[x][1]) for x in prev]; lk = [math.log(A[x][0]/A[x][2]) for x in prev]
    mc, sc = st.median(lc), st.pstdev(lc); mk, sk = st.median(lk), st.pstdev(lk)
    c, i, k = A[d]; zc = (math.log(c/i) - mc)/sc; zk = (math.log(c/k) - mk)/sk
    fc = '●' if abs(zc) > 2 else ' '; fk = '●' if abs(zk) > 2 else ' '
    flags.append((d, zc, zk))
    p(f"  {d[5:]}: CPM {c/i*1000:,.0f}{fc}（ふだん {math.exp(mc)*1000:,.0f}・{zc:+.1f}σ）｜クリック1回 {c/k:.0f}円{fk}（ふだん {math.exp(mk):.0f}・{zk:+.1f}σ）")
hi = [d for d, zc, zk in flags if zc > 2]
p(f"  CPM が ふだんの範囲の上の外: {'・'.join(x[5:] for x in hi)}")
# 10/4 以降で、同じことが前にあったか（30日の窓がそろう 11/3 以降）
allhi = []
for d in ds:
    j = ds.index(d)
    if j < 30: continue
    prev = ds[j-30:j]; lc = [math.log(A[x][0]/A[x][1]) for x in prev]
    if (math.log(A[d][0]/A[d][1]) - st.median(lc))/st.pstdev(lc) > 2: allhi.append(d)
p(f"  {ds[30]}〜11/30 で CPM が上の外だった日: {'・'.join(x[5:] for x in allhi)}（{len(allhi)}日／{len(ds)-30}日）")

# ---------- ④ 消化と CPM ----------
cons = {'11-17': 99, '11-18': 102, '11-19': 103, '11-20': 94, '11-21': 105, '11-22': 109, '11-23': 111, '11-24': 105,
        '11-25': 89, '11-26': 96, '11-27': 97, '11-28': 96, '11-29': 98, '11-30': 86}
# ↑ o1130/deep_1201.txt の ② の行をそのまま読む（下で照合）
dl = [l for l in open(H + 'o1130/deep_1201.txt', encoding='utf-8') if l.startswith('  11-17（火）')][0]
for k, v in cons.items():
    assert f"{k}（" in dl and re.search(re.escape(k) + r'（.）' + str(v) + '%', dl), k
p('■ ④ 消化（広告費÷日予算の合計）と アカウントの CPM')
xs = []; ys = []
for k, v in cons.items():
    d = '2026-' + k; c, i, _ = A[d]; xs.append(v); ys.append(c/i*1000)
    p(f"  {k}: 消化 {v}%・CPM {c/i*1000:,.0f}")
mx, my = st.mean(xs), st.mean(ys)
r = sum((a-mx)*(b-my) for a, b in zip(xs, ys)) / math.sqrt(sum((a-mx)**2 for a in xs) * sum((b-my)**2 for b in ys))
p(f"  14日の相関（消化 × CPM）: {r:+.2f}（14日だけ・顔ぶれの入れ替わりも混ざる）")

open(W + 'q_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))

# ---------- ⑤ ナノ: 動画を足す基準（クリック率）と 11/30 の時間別のカート ----------
out2 = []
def q(*a): out2.append(' '.join(str(x) for x in a))
def ctr(ds_):
    i = sum(num(meta[d]['impressions']) for d in ds_); k = sum(num(meta[d]['link_clicks']) for d in ds_)
    return k / i, k, i
def judge(a, b, thr, label):
    ra, ka, ia = ctr(a); rb, kb, ib = ctr(b)
    # クリック数からの偶然のぶれ（±2σ）: 比の log の σ ≈ sqrt(1/ka + 1/kb)
    s = math.sqrt(1/ka + 1/kb); z = math.log(ra/rb) / s
    hit = (ra/rb - 1) <= -thr and z < -2
    q(f"  {label}: {ra*100:.2f}%（{ka:.0f}クリック）↔ {rb*100:.2f}%（{kb:.0f}）＝ {(ra/rb-1)*100:+.0f}%・{z:+.1f}σ → {'当たる' if hit else '当たらない'}（線 −{thr*100:.0f}% かつ −2σ の外）")
q('■ ⑤ ナノ: 動画を足す基準の数字（キャンペーン全体のクリック率で計算。広告ごとの取り分はここでは見ていない）')
d3 = ['2026-11-28', '2026-11-29', '2026-11-30']; d7 = [f'2026-11-{x}' for x in range(21, 28)]
d7b = [f'2026-11-{x}' for x in range(24, 31)]; d14 = [f'2026-11-{x:02d}' for x in range(10, 24)]
judge(d3, d7, 0.15, '急な落ち込み（直近3日 11/28〜30 ↔ その前の7日 11/21〜27）')
judge(d7b, d14, 0.10, 'ゆっくりした落ち込み（直近7日 11/24〜30 ↔ その前の14日 11/10〜23）')
hr = json.load(open(W + 'shop_nano_lp_hourly_1130_raw.json'))
hh = {int(r[0]): (int(r[1]), int(r[2]), int(r[3])) for r in hr['rows']}
assert sum(v[1] for v in hh.values()) == lpd['2026-11-30'][1]
for a, b in [(0, 10), (11, 16), (17, 23)]:
    s = sum(hh.get(h, (0, 0, 0))[0] for h in range(a, b+1)); c = sum(hh.get(h, (0, 0, 0))[1] for h in range(a, b+1))
    q(f"  11/30 {a}〜{b}時台: 商品ページの来訪 {s}・カート {c}（{c/s*100:.1f}%｜7日 {CA7/S7*100:.1f}%）")
pu = json.load(open(W + 'products_updated_1201_raw.json'))['data']['products']['nodes']
n30 = sum(1 for x in pu if x['updatedAt'] >= '2026-11-29T15:00:00Z')
q(f"  商品の更新時刻（updatedAt）が 11/30（日本時間）の商品: {n30}本（ナノだけではない。何が変わったかは記録から見えない）")
open(W + 'q_1201.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n')
print('\n'.join(out2))
