# -*- coding: utf-8 -*-
"""12/11 17時台 ユーザー「なんで急にパフォ悪化したのか、これを徹底的に広告単位で分析して欲しい」

窓:  その前 = 11/13〜11/26（14日）／前 = 11/27〜12/07（11日・利益が良かった時期）／後 = 12/08〜12/10（終日3日）／今日 = 12/11 0時〜17:0x（途中）
物:  Meta（広告ごと・日ごと）= data/daily/daily_ad_video.csv（〜12/10）＋ meta_ad_today_1705_raw.json（12/11 途中）
     注文（広告の印 utm_content ごと）= data/daily/daily_utm_content.csv（〜12/10）＋ shop_sess_utm_windows_raw.json の s（12/11 途中）
     来訪→カート→決済画面→購入（広告の印ごと・Shopify sessions）= shop_sess_utm_windows_raw.json（b0・b1・夜）＋ shop_sess_utm_day_1208_1211_raw.json
     粗利の割合（商品ごと）= scripts/daily/w1210.py の積み直し（売上−原価）
式:  利益 ＝ 粗利 − 広告費／粗利 ＝ 広告費 ÷ 1人呼ぶ値段 × 来た100人の注文 ÷ 100 × 1注文の粗利／1人呼ぶ値段 ＝ 見せる値段 ÷（クリック率×10）
     前 → 後 の利益の差を、広告ごとに 量・見せる値段・クリック率・買う割合・1注文の粗利 に分ける（対数平均で割り振る＝足すと差に一致）
注文は印（utm_content＝広告ID）つきだけ。印の無い注文・印が広告IDでない注文は「印なし」として別に出す。"""
import io, contextlib, csv, json, math, collections, datetime, os
ROOT = '/home/user/LOOana/'; os.chdir(ROOT)
HERE = 'scripts/daily/ic1211/adlevel/'
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1210.py').read(), g)
agg, WIN = g['agg'], g['WIN']
def span(a, b):
    a, b = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    return [(a + datetime.timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]
PRE = span('2026-11-13', '2026-11-26'); B = span('2026-11-27', '2026-12-07'); A = span('2026-12-08', '2026-12-10'); T = '2026-12-11'
C2P = {}
for p, c in g['MAP'].items(): C2P[c] = p
for p, cs in g['MULTI'].items():
    for c in cs: C2P[c] = p
def prod(c): return C2P.get(c, c)
# ---- Meta（広告×日）
M = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0]))
INFO = {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] < PRE[0]: continue
    x = M[r['ad_id']][r['date']]
    for i, k in enumerate(('cost', 'imp', 'link_clicks', 'video_3s', 'purchases')): x[i] += int(float(r[k] or 0))
    INFO[r['ad_id']] = (r['campaign'], r['adset'], r['ad'])
mt = json.load(open(HERE + 'meta_ad_today_1705_raw.json'))
cols = mt['requested_field_ids']
for l in mt['data'].splitlines()[1:]:
    p = next(csv.reader([l.strip()]))
    d = dict(zip(cols, p)); f = lambda k: int(float(d[k])) if d[k] not in ('null', '') else 0
    M[d['ad_id']][T] = [f('cost'), f('impressions'), f('link_clicks'), f('action_video_view'), f('offsite_conversions_fb_pixel_purchase')]
    INFO[d['ad_id']] = (d['adcampaign_name'], d['adset_name'], d['ad_name'])
# ---- 印 → 広告ID
ALIAS = {'52575817432012': '52550574687012', '52575817434812': '52550574687012'}   # W固定スマホ車載ホルダー（主）の印（Meta の ID と違う番号で入る）
CAT_CAMP, CAT_AD = '6966272711008', '6966272711208'
def adof(camp, content):
    if content in INFO: return content
    if content in ALIAS: return ALIAS[content]
    if camp == CAT_CAMP and content == 'Facebook_UA': return CAT_AD
    return None
# ---- 印つきの注文（広告×日）
U = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
UNT = collections.defaultdict(lambda: [0, 0])   # 日ごとの「印なし・印が広告IDでない」
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['date'] < PRE[0]: continue
    k = adof(r['utm_campaign'], r['utm_content']); net = int(r['gross']) - abs(int(r['disc']))
    x = U[k][r['date']] if k else UNT[r['date']]; x[0] += int(r['orders']); x[1] += net
W = json.load(open(HERE + 'shop_sess_utm_windows_raw.json'))['data']
for r in W['s']['tableData']['rows']:
    k = adof(r['order_utm_campaign'] or '', r['order_utm_content'] or ''); net = int(float(r['gross_sales'])) - abs(int(float(r['discounts'])))
    x = U[k][T] if k else UNT[T]; x[0] += int(r['orders']); x[1] += net
# ---- 来訪の流れ（広告の印ごと）
def fun(rows, keyf=lambda r: 'all'):
    o = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
    for r in rows:
        k = adof(r['utm_campaign'] or '', r['utm_content'] or '') or ('印なし' if not r['utm_content'] and not r['utm_campaign'] else 'ほか')
        x = o[keyf(r)][k]
        for i, c in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): x[i] += int(r[c])
    return o
F_PRE = fun(W['b0']['tableData']['rows'])['all']; F_B = fun(W['b1']['tableData']['rows'])['all']; F_BN = fun(W['nb']['tableData']['rows'])['all']
DAYROWS = json.load(open(HERE + 'shop_sess_utm_day_1208_1211_raw.json'))['rows']
F_D = fun(DAYROWS, lambda r: r['day'][:10])
F_E = fun(W['na1']['tableData']['rows'], lambda r: r['day'][:10])    # 0〜8時台（12/09〜12/11）
F_L = fun(W['na2']['tableData']['rows'], lambda r: r['day'][:10])    # 22〜23時台（12/08〜12/10）
def addf(*xs):
    o = collections.defaultdict(lambda: [0, 0, 0, 0])
    for x in xs:
        for k, v in x.items():
            for i in range(4): o[k][i] += v[i]
    return o
def subf(a, *bs):
    o = collections.defaultdict(lambda: [0, 0, 0, 0])
    for k, v in a.items(): o[k] = list(v)
    for b in bs:
        for k, v in b.items():
            for i in range(4): o[k][i] -= v[i]
    return o
F_A = addf(*[F_D[d] for d in A]); F_T = F_D[T]
# ---- 粗利の割合（商品ごと・窓ごと）
def ratio(days, tag):
    WIN[tag] = days; N, DC, Q, K = agg(days, tag)
    r = {p: (N[p] - K.get(p, 0)) / N[p] for p in N if N[p] > 0}
    tn = sum(N.values()); r['__store__'] = (tn - sum(K.values())) / tn
    return r, tn, tn - sum(K.values())
R_PRE, N_PRE, GP_PRE = ratio(PRE, 'al_pre'); R_B, N_B, GP_B = ratio(B, 'al_b'); R_A, N_A, GP_A = ratio(A, 'al_a'); R_BA, _, _ = ratio(B + A, 'al_ba')
def rat(R, ad):
    c = INFO[ad][0]
    if c.startswith('カタログ'): return R['__store__']
    return R.get(prod(c), R_BA.get(prod(c), R_BA['__store__']))
def label(ad):
    c, s, a = INFO[ad]; p = prod(c)
    if c.startswith('カタログ'): return 'カタログ全部（テスト）'
    import re
    m_ = re.search(r'\s*[vV](\d+)$', c); base = f'{p} v{m_.group(1)}' if m_ else p
    if s != c: base = s if s.startswith(p) else f'{p}｜{s}'
    elif sum(1 for k, v in INFO.items() if v[0] == c and v[1] != c and any(M[k].get(d, [0])[0] for d in A)) > 0: base += '（主）'
    return f'{base} 広告{a}'
def st(ad, days, R, F=None):
    days = [days] if isinstance(days, str) else days
    c, i, k, v, mp = [sum(M[ad].get(d, [0] * 5)[j] for d in days) for j in range(5)]
    o, s = [sum(U[ad].get(d, [0, 0])[j] for d in days) for j in range(2)]
    gp = s * rat(R, ad)
    x = dict(n=len(days), cost=c, imp=i, clk=k, v3=v, mp=mp, o=o, s=s, gp=gp, prof=gp - c,
             cpm=c / i * 1000 if i else 0, ctr=k / i * 100 if i else 0, cpc=c / k if k else 0, cvr=o / k * 100 if k else 0, mpo=gp / o if o else 0,
             bai=gp / c if c else 0, v2=v / i * 100 if i else 0, v3r=k / v * 100 if v else 0)
    if F is not None: x['f'] = F.get(ad, [0, 0, 0, 0])
    return x
def pois_le(k, lam):
    if lam <= 0: return 1.0
    return min(1.0, sum(math.exp(-lam + x * math.log(lam) - math.lgamma(x + 1)) for x in range(int(k) + 1)))
def pois_ge(k, lam): return 1.0 if k <= 0 else max(0.0, 1 - pois_le(k - 1, lam))
def binom_le(k, n, p):
    if n <= 0 or p <= 0: return 1.0
    if p >= 1: return 1.0 if k >= n else 0.0
    return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1) + x * math.log(p) + (n - x) * math.log(1 - p)) for x in range(int(k) + 1)))
def pct(x): return f'{x * 100:.0f}%' if x >= 0.095 else f'{x * 100:.1f}%' if x >= 0.001 else '0.1%未満'
out = []
def P(s=''): out.append(s)
ADS = [a for a in INFO if sum(M[a].get(d, [0])[0] for d in B + A + [T]) > 0]
SP, SB, SA, ST_ = ({a: st(a, w, R, F) for a in ADS} for w, R, F in ((PRE, R_PRE, F_PRE), (B, R_B, F_B), (A, R_A, F_A), (T, R_BA, F_T)))
tot = lambda S, k: sum(x[k] for x in S.values())
P('■ 広告1本ずつで見た「急に悪くなった理由」（12/11 17:0x・Meta と Shopify の印つきの注文）')
P(f'  窓: その前 {PRE[0][5:]}〜{PRE[-1][5:]}（14日）／前 {B[0][5:]}〜{B[-1][5:]}（11日）／後 {A[0][5:]}〜{A[-1][5:]}（終日3日）／今日 12-11 0時〜17:0x（途中・広告費は取り込み途中）')
P()
P('① 店全体（1日あたり・商品の表と同じ売上−原価−広告費）と、広告の印つきの注文で数えた分')
for lab, days, S, n_, gp_ in (('その前', PRE, SP, N_PRE, GP_PRE), ('前', B, SB, N_B, GP_B), ('後', A, SA, N_A, GP_A)):
    n = len(days); cost = sum(M[a].get(d, [0])[0] for a in M for d in days)
    tc, tg, to, tk = tot(S, 'cost'), tot(S, 'gp'), tot(S, 'o'), tot(S, 'clk')
    un = sum(UNT[d][1] for d in days); uo = sum(UNT[d][0] for d in days)
    P(f'  {lab}: 店の利益 {(gp_ - cost) / n:>9,.0f}円/日（粗利 {gp_ / n:,.0f}・広告費 {cost / n:,.0f}・倍率 {gp_ / cost:.2f}）｜印つき: 注文 {to / n:.1f}件/日・粗利 {tg / n:,.0f}・倍率 {tg / tc:.2f}・1人呼ぶ値段 {tc / tk:.0f}円・来た100人の注文 {to / tk * 100:.2f}件｜印なしの注文 {uo / n:.1f}件/日・売上 {un / n:,.0f}円/日')
tc, tg, to, tk = tot(ST_, 'cost'), tot(ST_, 'gp'), tot(ST_, 'o'), tot(ST_, 'clk')
P(f'  今日（途中）: 広告費 {tc:,.0f}・印つきの注文 {to}件・粗利 {tg:,.0f}・倍率 {tg / tc:.2f}・1人呼ぶ値段 {tc / tk:.0f}円・来た100人の注文 {to / tk * 100:.2f}件｜印なしの注文 {UNT[T][0]}件・売上 {UNT[T][1]:,.0f}円')
# ---- ② 分解
P()
P('② 前 → 後 の利益の差（1日あたり・印つき）を広告ごとに分ける')
P('   広告｜利益/日 前 → 後（差）｜うち 量・見せる値段・クリック率・買う割合・1注文の粗利｜倍率 その前 → 前 → 後 → 今日｜注文 後（前の買われ方なら・その数以下〔以上〕の確率）｜3日の窓での位置')
rows = []; SUMP = collections.Counter(); OTHER = []
def roll(ad, key):
    ds = [d for d in PRE + B]; v = []
    for i in range(len(ds) - 2):
        w = ds[i:i + 3]; x = st(ad, w, R_BA)
        if x['clk'] >= 0.5 * SA[ad]['clk'] and x['cost'] > 0: v.append(x[key])
    return v
for a in ADS:
    b, x, t, p0 = SB[a], SA[a], ST_[a], SP[a]
    pb, pa = b['prof'] / len(B), x['prof'] / len(A)
    if b['cost'] < 3000 * len(B) / 11 * 3 or x['cost'] < 3000:   # どちらかの窓でほとんど出ていない広告は「試し・入れ替わり」へ
        OTHER.append((a, pb, pa)); continue
    g0, g1 = b['gp'] / len(B), x['gp'] / len(A); c0, c1 = b['cost'] / len(B), x['cost'] / len(A)
    if g0 > 0 and g1 > 0 and b['o'] and x['o']:
        L = (g1 - g0) / math.log(g1 / g0) if abs(g1 - g0) > 1e-9 else g0
        parts = dict(量=L * math.log(c1 / c0) - (c1 - c0), 見せる値段=L * math.log(b['cpm'] / x['cpm']), クリック率=L * math.log(x['ctr'] / b['ctr']),
                     買う割合=L * math.log(x['cvr'] / b['cvr']), 粗利=L * math.log(x['mpo'] / b['mpo']))
    else:
        parts = dict(量=0, 見せる値段=0, クリック率=0, 買う割合=pa - pb, 粗利=0)
    assert abs(sum(parts.values()) - (pa - pb)) < 1, (a, parts, pa - pb)
    for k, v in parts.items(): SUMP[k] += v
    exp = x['clk'] * b['cvr'] / 100
    pr = pois_le(x['o'], exp) if x['o'] <= exp else pois_ge(x['o'], exp)
    rb = roll(a, 'bai'); pos = sum(1 for v in rb if v < x['bai'])
    rows.append((pa - pb, a, pb, pa, parts, exp, pr, pos, len(rb)))
rows.sort()
for d, a, pb, pa, parts, exp, pr, pos, nrb in rows:
    b, x, t, p0 = SB[a], SA[a], ST_[a], SP[a]
    bp = f"{p0['bai']:.2f}" if p0['cost'] > 20000 else '—'
    P(f"  {label(a)}｜{pb:>+8,.0f} → {pa:>+8,.0f}（{d:+,.0f}）｜量 {parts['量']:+,.0f}・見せる値段 {parts['見せる値段']:+,.0f}・クリック率 {parts['クリック率']:+,.0f}・買う割合 {parts['買う割合']:+,.0f}・1注文の粗利 {parts['粗利']:+,.0f}"
      f"｜倍率 {bp} → {b['bai']:.2f} → {x['bai']:.2f} → {t['bai']:.2f}｜注文 {x['o']}件（{exp:.1f}件・{'以下' if x['o'] <= exp else '以上'} {pct(pr)}）｜3日の窓 {nrb}個のうち下から {pos + 1}番目")
P(f"  ── 続けて出ている広告 {len(rows)}本の合計: {sum(r[2] for r in rows):+,.0f} → {sum(r[3] for r in rows):+,.0f}（{sum(r[0] for r in rows):+,.0f}）＝ 量 {SUMP['量']:+,.0f}・見せる値段 {SUMP['見せる値段']:+,.0f}・クリック率 {SUMP['クリック率']:+,.0f}・買う割合 {SUMP['買う割合']:+,.0f}・1注文の粗利 {SUMP['粗利']:+,.0f}")
P('  ── 試し・入れ替わり（どちらかの窓でほとんど出ていない広告）')
ob = oa = 0
for a, pb, pa in sorted(OTHER, key=lambda x: x[2] - x[1]):
    ob += pb; oa += pa
    if abs(pa - pb) >= 300: P(f"     {label(a)}｜{pb:+,.0f} → {pa:+,.0f}（{pa - pb:+,.0f}）｜広告費/日 {SB[a]['cost'] / len(B):,.0f} → {SA[a]['cost'] / len(A):,.0f}・注文 {SB[a]['o']} → {SA[a]['o']}件")
P(f'     小計 {ob:+,.0f} → {oa:+,.0f}（{oa - ob:+,.0f}）')
# 止めた広告（前の窓だけ・INFO にあるが後に広告費なし）
stopped = [a for a in INFO if a not in ADS and sum(M[a].get(d, [0])[0] for d in B) > 0]
# 印なし
def storeprof(days, gp_): return (gp_ - sum(M[a].get(d, [0])[0] for a in M for d in days)) / len(days)
sb, sa = storeprof(B, GP_B), storeprof(A, GP_A)
tb, ta = tot(SB, 'prof') / len(B), tot(SA, 'prof') / len(A)
P(f'  ── つき合わせ: 店の利益 {sb:,.0f} → {sa:,.0f}（{sa - sb:+,.0f}）＝ 印つきの広告の利益 {tb:,.0f} → {ta:,.0f}（{ta - tb:+,.0f}）＋ 印なしの注文の粗利 {sb - tb:,.0f} → {sa - ta:,.0f}（{(sa - ta) - (sb - tb):+,.0f}）')
# ---- ③ 要素ごと（広告1本ずつ）
P()
P('③ 広告ごとの4つの要素（その前 → 前 → 後 → 今日）')
P('   広告｜広告費/日｜見せる値段（円/1,000回）｜クリック率｜1人呼ぶ値段｜来た100人の注文（印つき）｜1注文の粗利｜② 3秒まで見た｜③ 見た人が押す')
def f4(k, fmt, a, minc=0):
    v = []
    for S in (SP, SB, SA, ST_):
        x = S[a]; v.append(fmt.format(x[k]) if x['cost'] > minc and (k not in ('cvr', 'mpo') or x['clk'] > 0) else '—')
    return ' → '.join(v)
order = [r[1] for r in rows] + [a for a, _, _ in OTHER if SA[a]['cost'] + ST_[a]['cost'] > 3000]
for a in order:
    P(f"  {label(a)}｜{SP[a]['cost'] / len(PRE):,.0f} → {SB[a]['cost'] / len(B):,.0f} → {SA[a]['cost'] / len(A):,.0f} → {ST_[a]['cost']:,.0f}（途中）｜{f4('cpm', '{:,.0f}', a)}｜{f4('ctr', '{:.2f}%', a)}｜{f4('cpc', '{:.0f}円', a)}｜{f4('cvr', '{:.2f}', a)}｜{f4('mpo', '{:,.0f}', a)}｜{f4('v2', '{:.1f}%', a)}｜{f4('v3r', '{:.1f}%', a)}")
# 共通の動き: 続けて出ている広告で、後 ÷ 前
P()
P('   続けて出ている広告で「後 ÷ 前」（広告費の重みつき・同じ広告どうし）')
def common(k, S1, S0, ads, inv=False):
    w = sum(S1[a]['cost'] for a in ads); v = 0
    for a in ads:
        if S0[a][k] > 0 and S1[a][k] > 0: v += S1[a]['cost'] / w * math.log(S1[a][k] / S0[a][k])
    return math.exp(v)
ca = [r[1] for r in rows]
for k, nm in (('cpm', '見せる値段'), ('ctr', 'クリック率'), ('cpc', '1人呼ぶ値段'), ('cvr', '来た100人の注文'), ('mpo', '1注文の粗利'), ('bai', '倍率')):
    ups = sum(1 for a in ca if SA[a][k] > SB[a][k]); P(f"     {nm}: 後÷前 ×{common(k, SA, SB, ca):.2f}（上がった広告 {ups}本／{len(ca)}本）・前÷その前 ×{common(k, SB, SP, [a for a in ca if SP[a]['cost'] > 20000]):.2f}")
ea = sum(SA[a]['clk'] * SB[a]['cvr'] / 100 for a in ca); oa_ = sum(SA[a]['o'] for a in ca)
ep = sum(SA[a]['clk'] * SP[a]['cvr'] / 100 for a in ca if SP[a]['clk'] > 0); op = sum(SA[a]['o'] for a in ca if SP[a]['clk'] > 0)
P(f'     注文（後・{len(ca)}本）: 前の買われ方なら {ea:.1f}件 → 実際 {oa_}件（この数以下 {pct(pois_le(oa_, ea))}）／その前（11/13〜26）の買われ方なら {ep:.1f}件 → 実際 {op}件（{pct(pois_le(op, ep))}）')
et = sum(ST_[a]['clk'] * SB[a]['cvr'] / 100 for a in ca); ot = sum(ST_[a]['o'] for a in ca)
P(f'     注文（今日・途中）: 前の買われ方なら {et:.1f}件 → 実際 {ot}件（この数以下 {pct(pois_le(ot, et))}）※ 今日クリックした人の注文はこのあとも入る')
# ---- ④ 来訪の流れ
P()
P('④ 広告ごとの「来訪 → カート → 決済画面 → 購入」（Shopify・広告の印つきの来訪）')
P('   広告｜来訪÷クリック 前 → 後｜カートに入れる割合 その前 → 前 → 後 → 今日（後＋今日のカート数・前の割合なら・その数以下の確率）｜決済画面からの完了 前 → 後＋今日（確率）｜来訪あたり購入 前 → 後 → 今日')
def r_(a, b): return a / b * 100 if b else 0
FT = collections.Counter()
for a in order:
    fp, fb, fa, ft = SP[a]['f'], SB[a]['f'], SA[a]['f'], ST_[a]['f']
    if fb[0] < 100 and fa[0] < 60: continue
    n2 = fa[0] + ft[0]; c2 = fa[1] + ft[1]; pc = fb[1] / fb[0] if fb[0] else 0
    k2 = fa[2] + ft[2]; b2 = fa[3] + ft[3]; pk = min(1, fb[3] / fb[2]) if fb[2] else 0
    pcart = binom_le(c2, n2, pc) if pc else 1; pbuy = binom_le(b2, k2, pk) if pk else 1
    if fb[0]:
        FT['n'] += n2; FT['c'] += c2; FT['ec'] += n2 * pc; FT['k'] += k2; FT['b'] += b2; FT['eb'] += k2 * pk
    P(f"  {label(a)}｜{r_(fb[0], SB[a]['clk']) / 100:.2f} → {r_(fa[0], SA[a]['clk']) / 100:.2f}｜{r_(fp[1], fp[0]):.1f}% → {r_(fb[1], fb[0]):.1f}% → {r_(fa[1], fa[0]):.1f}% → {r_(ft[1], ft[0]):.1f}%（{c2}／{n2 * pc:.1f}・{pct(pcart)}）"
      f"｜{r_(fb[3], fb[2]):.0f}% → {r_(b2, k2):.0f}%（{b2}／{k2}人・{pct(pbuy)}）｜{r_(fb[3], fb[0]):.2f}% → {r_(fa[3], fa[0]):.2f}% → {r_(ft[3], ft[0]):.2f}%")
P(f"   合計（前の窓にもある広告）: カート {FT['c']}（前の割合なら {FT['ec']:.1f}・この数以下 {pct(pois_le(FT['c'], FT['ec']))}）／決済画面 {FT['k']}人 → 購入 {FT['b']}（前の割合なら {FT['eb']:.1f}・{pct(pois_le(FT['b'], FT['eb']))}）")
for nm, key in (('印なしの来訪（参照元なし・検索など）', '印なし'),):
    fb, fa, ft, fp = F_B[key], F_A[key], F_T[key], F_PRE[key]
    P(f"   {nm}: 来訪/日 {fp[0] / 14:.0f} → {fb[0] / 11:.0f} → {fa[0] / 3:.0f} → {ft[0]}（途中）｜カート {r_(fp[1], fp[0]):.1f}% → {r_(fb[1], fb[0]):.1f}% → {r_(fa[1], fa[0]):.1f}% → {r_(ft[1], ft[0]):.1f}%｜来訪あたり購入 {r_(fp[3], fp[0]):.2f}% → {r_(fb[3], fb[0]):.2f}% → {r_(fa[3], fa[0]):.2f}% → {r_(ft[3], ft[0]):.2f}%")
# ---- ⑤ 夜と昼
P()
P('⑤ 夜（22時〜翌8時台）と昼（9〜21時台）に分けた、広告ごとのカートに入れる割合')
F_BD = subf(F_B, F_BN)
NIGHT = {'12/08の夜': addf(F_L['2026-12-08'], F_E['2026-12-09']), '12/09の夜': addf(F_L['2026-12-09'], F_E['2026-12-10']), '12/10の夜': addf(F_L['2026-12-10'], F_E['2026-12-11'])}
DAYT = {'12/09の昼': subf(F_D['2026-12-09'], F_E['2026-12-09'], F_L['2026-12-09']), '12/10の昼': subf(F_D['2026-12-10'], F_E['2026-12-10'], F_L['2026-12-10']), '12/11の昼（9時〜17:0x）': subf(F_D[T], F_E[T])}
def totf(F, keys=None): return [sum(v[i] for k, v in F.items() if (keys is None or k in keys)) for i in range(4)]
adkeys = set(INFO)
tb_n, tb_d = totf(F_BN, adkeys), totf(F_BD, adkeys)
P(f"   広告の印つきの来訪の合計｜前（11/27〜12/07）: 夜 カート {r_(tb_n[1], tb_n[0]):.1f}%・来訪あたり購入 {r_(tb_n[3], tb_n[0]):.2f}%／昼 カート {r_(tb_d[1], tb_d[0]):.1f}%・購入 {r_(tb_d[3], tb_d[0]):.2f}%")
for nm, F in list(NIGHT.items()) + list(DAYT.items()):
    t_ = totf(F, adkeys); base = tb_n if '夜' in nm else tb_d
    ec = t_[0] * base[1] / base[0]; eb = t_[0] * base[3] / base[0]
    P(f"     {nm}: 来訪 {t_[0]}・カート {t_[1]}（{r_(t_[1], t_[0]):.1f}%｜前の割合なら {ec:.1f}・この数以下 {pct(pois_le(t_[1], ec))}）・購入 {t_[3]}（{r_(t_[3], t_[0]):.2f}%｜{eb:.1f}・{pct(pois_le(t_[3], eb))}）")
P('   広告ごと｜夜のカート 前 → 12/09の夜＋12/10の夜（カート数／前の割合なら・確率）｜昼のカート 前 → 12/09〜12/11の昼（同）')
N2 = addf(NIGHT['12/09の夜'], NIGHT['12/10の夜']); D3 = addf(*DAYT.values())
for a in order:
    bn, bd, n2, d3 = F_BN.get(a, [0] * 4), F_BD.get(a, [0] * 4), N2.get(a, [0] * 4), D3.get(a, [0] * 4)
    if bn[0] < 80 or n2[0] < 25: continue
    pn, pd = bn[1] / bn[0], (bd[1] / bd[0] if bd[0] else 0)
    P(f"     {label(a)}｜夜 {pn * 100:.1f}% → {r_(n2[1], n2[0]):.1f}%（{n2[1]}／{n2[0] * pn:.1f}・{pct(binom_le(n2[1], n2[0], pn))}）｜昼 {pd * 100:.1f}% → {r_(d3[1], d3[0]):.1f}%（{d3[1]}／{d3[0] * pd:.1f}・{pct(binom_le(d3[1], d3[0], pd))}）")
P('   ※ 夜の数字は時間で切った取得（上位の行だけ）なので、来訪の少ない行が少し欠ける。12/08 の 0〜8時台は取っていない')
# ---- ⑥ 日ごと（後の3日＋今日）
P()
P('⑥ 広告ごとの日ごとの注文（印つき）と倍率: 12/08｜12/09｜12/10｜12/11（途中）｜前の買われ方なら4日で何件')
for a in order:
    v = []
    for d in A + [T]:
        x = st(a, d, R_A if d != T else R_BA); v.append(f"{x['o']}件・{x['bai']:.2f}" if x['cost'] > 0 else '—')
    exp4 = sum(M[a].get(d, [0] * 5)[2] for d in A + [T]) * SB[a]['cvr'] / 100; o4 = sum(U[a].get(d, [0])[0] for d in A + [T])
    tail = f"｜前なら {exp4:.1f}件 → 実際 {o4}件（{'以下' if o4 <= exp4 else '以上'} {pct(pois_le(o4, exp4) if o4 <= exp4 else pois_ge(o4, exp4))}）" if SB[a]['o'] else ''
    P(f"  {label(a)}｜{'｜'.join(v)}{tail}")
open(HERE + 'adlevel_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
