# -*- coding: utf-8 -*-
"""12/03 ユーザー「競合のECサイトとかトレンドで大型セールとかぶったとき収益ってどうなるのかリサーチしてくれる？」の LOOTY 側。
ほかの EC の大きなセール（Amazon プライムデー・楽天スーパーSALE 9月・Amazon プライム感謝祭・Amazon ブラックフライデー）の期間に、
LOOTY の 売上・注文・利益・倍率・買う率 がどうだったかを、「同じ曜日の1週前（直前）」「2週前」「1週後（直後）」と並べる。
ふだんの揺れは、セールを含まない同じ長さの窓を同じやり方で比べた分布（窓は重なり合うので目安）。

入力（どれも実測・このスクリプトに数字は書いていない）:
  data/daily/daily_sales.csv・daily_ad.csv（6/29〜12/02）／原価は scripts/product_tabs.py の表（noise_band.py と同じ読み方）
  sales_daily_0629_1202_raw.json（注文数・Shopify FROM sales TIMESERIES day。売上は daily_sales.csv と全日一致を確かめる）
  sess_source_daily_0629_1202_raw.json（来訪・カート・決済画面・購入を 日×入口 で）
  Meta キャンペーン×日: ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json ＋ o1202/meta_camp_1201_1202_raw.txt（12/02 は暫定）
セールの日程は外の情報（ic1201/cpmsale/web_sales_1201.txt）。"""
import json, re, csv, sys, math, collections, datetime as dt, statistics as st
R = '/home/user/LOOana/'; W = R + 'scripts/daily/ic1203/sale/'
D = lambda x: dt.date.fromisoformat(x)
sh = lambda d, k: (D(d) + dt.timedelta(k)).isoformat()
def span(a, b):
    o = []; k = 0
    while sh(a, k) <= b: o.append(sh(a, k)); k += 1
    return o
HOL = {'2026-07-20', '2026-08-11', '2026-09-21', '2026-09-22', '2026-09-23', '2026-10-12', '2026-11-03', '2026-11-23'}
# ---- 日ごとの数字 ----
NET = collections.defaultdict(int); AD = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv')): NET[r['date']] += int(r['gross']) - int(r['disc'])
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')): AD[r['date']] += float(r['cost'])
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=dt, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
CO = collections.defaultdict(float); NOCOST = []
for n in g['S']:
    for r in g['series'](n):
        if r['cost'] is None and r['sales']: NOCOST.append((n, r['date'], r['sales']))
        CO[r['date']] += r['cost'] or 0
assert NOCOST == [('ロングニトリル家事手袋', '2026-10-29', 3980)], NOCOST   # 原価の表に無いのはこの1日・1個だけ（どのセールの窓にも入らない。noise_band.py と同じく原価0で数える）
sd = json.load(open(W + 'sales_daily_0629_1202_raw.json'))
ORD = {}
for d, o, gr, di, it in sd['rows']:
    assert int(float(gr)) + int(float(di)) == NET[d], (d, gr, di, NET[d])       # 売上は daily_sales.csv と全日一致
    ORD[d] = int(o)
SS = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))   # day -> source -> sessions, cart, checkout, done
for d, s_, *v in json.load(open(W + 'sess_source_daily_0629_1202_raw.json'))['rows']:
    for i, x in enumerate(v): SS[d][s_][i] += int(x)
ALLD = sorted(ORD); assert ALLD[0] == '2026-06-29' and ALLD[-1] == '2026-12-02' and len(ALLD) == 157
assert all(d in AD and d in SS for d in ALLD)
def agg(ds):
    a = dict(n=len(ds), ad=sum(AD[d] for d in ds), net=sum(NET[d] for d in ds), co=sum(CO[d] for d in ds), ord=sum(ORD[d] for d in ds))
    for key, pick in (('all', None), ('soc', 'social'), ('dir', 'direct')):
        t = [0, 0, 0, 0]
        for d in ds:
            for s_, v in SS[d].items():
                if pick is None or s_ == pick:
                    for i in range(4): t[i] += v[i]
        a[key] = t
    a['profit'] = a['net'] - a['co'] - a['ad']; a['bai'] = (a['net'] - a['co']) / a['ad']; a['roas'] = a['net'] / a['ad']
    a['rate'] = a['profit'] / a['net']; a['aov'] = a['net'] / a['ord']
    a['cvr'] = a['ord'] / a['all'][0]; a['scvr'] = a['soc'][3] / a['soc'][0]; a['scart'] = a['soc'][1] / a['soc'][0]
    a['sdone'] = a['soc'][3] / a['soc'][2]; a['vpa'] = a['all'][0] / a['ad'] * 1000; a['svpa'] = a['soc'][0] / a['ad'] * 1000
    return a
# ---- Meta（キャンペーン×日） ----
C = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
s = json.load(open(R + 'scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json'))['data']['data'].split('\n')
n0 = int(re.match(r'\[(\d+)\]', s[0]).group(1)); k0 = 0
for l in s[1:]:
    l = l.strip()
    if not l: continue
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1)
    v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += 0.0 if k == 'null' else float(k); k0 += 1
assert k0 == n0
for l in open(R + 'scripts/daily/o1202/meta_camp_1201_1202_raw.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    head, c, i, k, lpv, atc, pu = l.strip().rsplit(',', 6); d, camp = head.split(',', 1)
    v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += float(k)
camps = sorted({c for c, _ in C})
for d in ALLD:                                                   # Meta の日ごとの合計 ≒ daily_ad.csv（12/02 は暫定どうし）
    m = sum(C[(c, d)][0] for c in camps if (c, d) in C)
    assert abs(m - AD[d]) / AD[d] < 0.02, (d, m, AD[d])
def magg(ds, camp):
    t = [0.0, 0.0, 0.0]
    for d in ds:
        v = C.get((camp, d))
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
def mcompare(win, pre):
    """同じキャンペーンどうし（両方に表示 2,000・クリック 20 以上）。前の CPM・クリック率を、セールの期間の表示の割合でそろえる"""
    imp = cost = clk = 0.0; pcost = pclk = 0.0; used = 0
    for c in camps:
        w = magg(win, c); p = magg(pre, c)
        if w[1] < 2000 or p[1] < 2000 or w[2] < 20 or p[2] < 20: continue
        used += 1; imp += w[1]; cost += w[0]; clk += w[2]
        pcost += w[1] * p[0] / p[1]; pclk += w[1] * p[2] / p[1]
    if not used: return None
    cpm_w, cpm_p = cost / imp * 1000, pcost / imp * 1000; ctr_w, ctr_p = clk / imp, pclk / imp
    return dict(used=used, cpm=(cpm_p, cpm_w), ctr=(ctr_p, ctr_w), cpc=(pcost / pclk, cost / clk))
# ---- セールの期間（日本時間の日付。先行セールを含む） ----
SALES = [
    ('Amazon プライムデー', '2026-07-07', '2026-07-13', '先行 7/7〜9・本セール 7/10〜13', '2026-07-10'),
    ('楽天スーパーSALE 9月', '2026-09-04', '2026-09-10', '9/4 20時〜9/11 01:59', None),
    ('Amazon プライム感謝祭', '2026-10-13', '2026-10-19', '先行 10/13〜15・本セール 10/16〜19', '2026-10-16'),
    ('Amazon ブラックフライデー', '2026-11-27', '2026-12-02', '先行 11/27〜29・本セール 11/30〜12/7。ここでは 12/02 まで・12/02 の広告費は暫定', '2026-11-30'),
]
sale_days = set()
for nm, a, b, *_ in SALES: sale_days |= set(span(a, b))
sale_days |= set(span('2026-12-03', '2026-12-07'))
out = []
def P(x=''): print(x); out.append(x)
yen = lambda x: f"{x:,.0f}"
def line(tag, a):
    hol = ''
    return (f"    {tag}: 広告費 {yen(a['ad']/a['n'])}・売上 {yen(a['net']/a['n'])}・注文 {a['ord']/a['n']:.1f}件・利益 {yen(a['profit']/a['n'])}（どれも1日あたり）｜"
            f"倍率 {a['bai']:.2f}・売上÷広告費 {a['roas']:.2f}・利益率 {a['rate']*100:.1f}%・1注文 {yen(a['aov'])}円")
P('■ ① セールの期間と、その前後（同じ曜日どうし。直前＝1週前・直後＝1週後）')
RES = []
for nm, a, b, note, main in SALES:
    win = span(a, b); pre = [sh(d, -7) for d in win]; pre2 = [sh(d, -14) for d in win]; post = [sh(d, 7) for d in win]
    P(f"  {nm}（{a[5:]}〜{b[5:]}・{len(win)}日・{note}）")
    A = {}
    for tag, ds in (('2週前', pre2), ('直前', pre), ('セール', win), ('直後', post)):
        if ds[0] < ALLD[0] or ds[-1] > ALLD[-1]:
            P(f"    {tag}: データなし（{ds[0][5:]}〜{ds[-1][5:]}）"); continue
        A[tag] = agg(ds); h = [d[5:] for d in ds if d in HOL]
        P(line(f"{tag}（{ds[0][5:]}〜{ds[-1][5:]}{'・祝日 ' + '・'.join(h) if h else ''}）", A[tag]))
    w, p = A['セール'], A['直前']
    dprof = w['profit'] / w['n'] - p['profit'] / p['n']
    vol = (w['ad'] / w['n'] - p['ad'] / p['n']) * (p['bai'] - 1); eff = dprof - vol
    P(f"    セール ÷ 直前: 売上 ×{(w['net']/w['n'])/(p['net']/p['n']):.2f}・注文 ×{(w['ord']/w['n'])/(p['ord']/p['n']):.2f}・広告費 ×{(w['ad']/w['n'])/(p['ad']/p['n']):.2f}・"
      f"利益 ×{(w['profit']/w['n'])/(p['profit']/p['n']):.2f}（差 {dprof:+,.0f}/日 ＝ 量の分 {vol:+,.0f}・倍率の分 {eff:+,.0f}）・倍率 ×{w['bai']/p['bai']:.2f}・売上÷広告費 ×{w['roas']/p['roas']:.2f}")
    RES.append((nm, win, A))
    P()
P('■ ② セール ÷ 直前 の中身（売上÷広告費 ＝ 広告費あたりの来訪 × 注文÷来訪 × 1注文の売上）')
for nm, win, A in RES:
    w, p = A['セール'], A['直前']
    m = mcompare(win, [sh(d, -7) for d in win])
    P(f"  {nm}: 売上÷広告費 ×{w['roas']/p['roas']:.2f} ＝ 広告費1,000円あたりの来訪 ×{w['vpa']/p['vpa']:.2f}（{p['vpa']:.1f} → {w['vpa']:.1f}）× 注文÷来訪 ×{w['cvr']/p['cvr']:.2f}（{p['cvr']*100:.2f}% → {w['cvr']*100:.2f}%）× 1注文の売上 ×{w['aov']/p['aov']:.2f}（{yen(p['aov'])} → {yen(w['aov'])}円）")
    P(f"    広告から来た人（social）: 買う率 {p['scvr']*100:.2f}% → {w['scvr']*100:.2f}%（×{w['scvr']/p['scvr']:.2f}）・カートに入れる割合 {p['scart']*100:.2f}% → {w['scart']*100:.2f}%（×{w['scart']/p['scart']:.2f}）・決済画面からの完了 {p['sdone']*100:.1f}% → {w['sdone']*100:.1f}%（×{w['sdone']/p['sdone']:.2f}）")
    if m:
        P(f"    Meta（同じキャンペーン {m['used']}本）: CPM {yen(m['cpm'][0])} → {yen(m['cpm'][1])}（×{m['cpm'][1]/m['cpm'][0]:.2f}）・クリック率 {m['ctr'][0]*100:.2f}% → {m['ctr'][1]*100:.2f}%（×{m['ctr'][1]/m['ctr'][0]:.2f}）・クリック1回 {m['cpc'][0]:.0f} → {m['cpc'][1]:.0f}円（×{m['cpc'][1]/m['cpc'][0]:.2f}）")
P()
P('■ ③ ふだんの揺れと比べる（セールを含まない窓 ↔ その1週前。窓は1日ずつずらしたもので重なり合う＝目安）')
KEYS = [('売上÷広告費', lambda w, p: w['roas'] / p['roas']), ('倍率', lambda w, p: w['bai'] / p['bai']),
        ('利益/日', lambda w, p: w['profit'] / p['profit']), ('売上/日', lambda w, p: w['net'] / p['net']),
        ('注文÷来訪', lambda w, p: w['cvr'] / p['cvr']), ('social の買う率', lambda w, p: w['scvr'] / p['scvr']),
        ('広告費あたりの来訪', lambda w, p: w['vpa'] / p['vpa']), ('1注文の売上', lambda w, p: w['aov'] / p['aov'])]
for L in (7, 6):
    dist = collections.defaultdict(list); nwin = 0
    for a in ALLD:
        win = [sh(a, i) for i in range(L)]; pre = [sh(d, -7) for d in win]
        if pre[0] < ALLD[0] or win[-1] > ALLD[-1]: continue
        if any(x in sale_days for x in win + pre): continue
        w, p = agg(win), agg(pre); nwin += 1
        for k, f in KEYS: dist[k].append(f(w, p))
    P(f"  {L}日の窓 {nwin}個")
    for k, f in KEYS:
        xs = sorted(dist[k]); q = lambda pp: xs[int(pp * (len(xs) - 1))]
        s_ = f"    {k}: 10%点 ×{q(0.1):.2f}・中央値 ×{st.median(xs):.2f}・90%点 ×{q(0.9):.2f}"
        for nm, win, A in RES:
            if len(win) != L: continue
            v = f(A['セール'], A['直前']); below = sum(1 for x in xs if x <= v) / len(xs)
            s_ += f"｜{nm} ×{v:.2f}（これ以下は {below*100:.0f}%）"
        P(s_)
P()
P('■ ④ 先行セールの日と本セールの日（それぞれ同じ曜日の1週前と比べる）')
for nm, a, b, note, main in SALES:
    if not main: continue
    for tag, ds in (('先行', span(a, sh(main, -1))), ('本セール', span(main, b))):
        w, p = agg(ds), agg([sh(d, -7) for d in ds])
        P(f"  {nm} {tag}（{ds[0][5:]}〜{ds[-1][5:]}・{len(ds)}日）: 売上/日 ×{(w['net'])/(p['net']):.2f}・注文 {p['ord']} → {w['ord']}件・売上÷広告費 {p['roas']:.2f} → {w['roas']:.2f}（×{w['roas']/p['roas']:.2f}）・倍率 {p['bai']:.2f} → {w['bai']:.2f}・social の買う率 {p['scvr']*100:.2f}% → {w['scvr']*100:.2f}%・利益/日 {yen(p['profit']/p['n'])} → {yen(w['profit']/w['n'])}")
P()
P('■ ⑤ 4回を足す（セールの日 ↔ 同じ曜日の1週前。プライムデーの夏は金額が大きいので、比は回ごとの値も上に出している）')
allw = []; allp = []
for nm, a, b, *_ in SALES: allw += span(a, b); allp += [sh(d, -7) for d in span(a, b)]
w, p = agg(allw), agg(allp)
P(f"  {len(allw)}日: 売上÷広告費 {p['roas']:.2f} → {w['roas']:.2f}（×{w['roas']/p['roas']:.2f}）・倍率 {p['bai']:.2f} → {w['bai']:.2f}（×{w['bai']/p['bai']:.2f}）・利益率 {p['rate']*100:.1f}% → {w['rate']*100:.1f}%・social の買う率 {p['scvr']*100:.2f}% → {w['scvr']*100:.2f}%（×{w['scvr']/p['scvr']:.2f}）・1注文 {yen(p['aov'])} → {yen(w['aov'])}円")
# 日ごとの比（その日 ÷ 1週前の同じ曜日）: セールの日と、そうでない日
def dratio(d, f): return f(agg([d]), agg([sh(d, -7)]))
for k, f in KEYS[:2] + KEYS[5:6]:
    sv = [math.log(dratio(d, f)) for d in allw]
    ov = [math.log(dratio(d, f)) for d in ALLD if sh(d, -7) >= ALLD[0] and d not in sale_days and sh(d, -7) not in sale_days]
    se = math.sqrt(st.variance(sv) / len(sv) + st.variance(ov) / len(ov)); z = (st.mean(sv) - st.mean(ov)) / se
    P(f"  1日ずつの「その日 ÷ 1週前」の平均（対数）— {k}: セールの日 {len(sv)}日 ×{math.exp(st.mean(sv)):.3f}・そうでない日 {len(ov)}日 ×{math.exp(st.mean(ov)):.3f}・差は {z:+.1f}σ")
P()
P('■ ⑥ ブラックフライデーの1日ずつ（その日 ↔ 1週前の同じ曜日）')
for d in span('2026-11-27', '2026-12-02'):
    w, p = agg([d]), agg([sh(d, -7)])
    P(f"  {d[5:]}（{'月火水木金土日'[D(d).weekday()]}・{'先行' if d < '2026-11-30' else '本'}）: 売上 {yen(p['net'])} → {yen(w['net'])}・注文 {p['ord']} → {w['ord']}・売上÷広告費 {p['roas']:.2f} → {w['roas']:.2f}・倍率 {p['bai']:.2f} → {w['bai']:.2f}・利益 {yen(p['profit'])} → {yen(w['profit'])}・social の買う率 {p['scvr']*100:.2f}% → {w['scvr']*100:.2f}%")
open(W + 'sale_rev_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ---- ⑦ 楽天スーパーSALE 6月（6/4〜10）。data/daily は 6/29 からなので、売上・注文・来訪は Shopify を取り直し（5/21〜6/28）、広告費は Meta のキャンペーン×日の合計。
#        商品ごとの原価は出していないので、利益・倍率は出さない（売上÷広告費と買う率だけ）
out = open(W + 'sale_rev_1203.txt', encoding='utf-8').read().rstrip('\n').split('\n')
j = json.load(open(W + 'sales_daily_0521_0628_raw.json')); assert j['rowCount'] == 39
N6 = {d: int(float(gr)) + int(float(di)) for d, o, gr, di, it in j['rows']}; O6 = {d: int(o) for d, o, gr, di, it in j['rows']}
S6 = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
for d, s_, *v in json.load(open(W + 'sess_source_daily_0521_0628_raw.json'))['rows']:
    for i, x in enumerate(v): S6[d][s_][i] += int(x)
A6 = {d: sum(C[(c, d)][0] for c in camps if (c, d) in C) for d in N6}
def agg6(ds):
    a = dict(n=len(ds), ad=sum(A6[d] for d in ds), net=sum(N6[d] for d in ds), ord=sum(O6[d] for d in ds))
    a['sess'] = sum(v[0] for d in ds for v in S6[d].values()); soc = [sum(S6[d]['social'][i] for d in ds) for i in range(4)]
    a['roas'] = a['net'] / a['ad']; a['aov'] = a['net'] / a['ord']; a['cvr'] = a['ord'] / a['sess']; a['scvr'] = soc[3] / soc[0]; a['scart'] = soc[1] / soc[0]; a['sdone'] = soc[3] / soc[2]
    a['vpa'] = a['sess'] / a['ad'] * 1000
    return a
P()
P('■ ⑦ 楽天スーパーSALE 6月（06-04〜06-10・6/4 20時〜6/11 01:59）。data/daily より前の期間なので 売上÷広告費 と 買う率 だけ（利益・倍率は出していない）')
win = span('2026-06-04', '2026-06-10'); T6 = {}
for tag, k in (('2週前', -14), ('直前', -7), ('セール', 0), ('直後', 7)):
    ds = [sh(d, k) for d in win]; a = agg6(ds); T6[tag] = a
    P(f"    {tag}（{ds[0][5:]}〜{ds[-1][5:]}）: 広告費 {yen(a['ad']/7)}・売上 {yen(a['net']/7)}・注文 {a['ord']/7:.1f}件（1日あたり）｜売上÷広告費 {a['roas']:.2f}・1注文 {yen(a['aov'])}円・注文÷来訪 {a['cvr']*100:.2f}%・social の買う率 {a['scvr']*100:.2f}%・広告費1,000円あたりの来訪 {a['vpa']:.1f}")
w, p = T6['セール'], T6['直前']; m = mcompare(win, [sh(d, -7) for d in win])
P(f"    セール ÷ 直前: 売上 ×{w['net']/p['net']:.2f}・注文 ×{w['ord']/p['ord']:.2f}・広告費 ×{w['ad']/p['ad']:.2f}・売上÷広告費 ×{w['roas']/p['roas']:.2f} ＝ 広告費あたりの来訪 ×{w['vpa']/p['vpa']:.2f} × 注文÷来訪 ×{w['cvr']/p['cvr']:.2f} × 1注文の売上 ×{w['aov']/p['aov']:.2f}｜social の買う率 ×{w['scvr']/p['scvr']:.2f}・カートに入れる割合 ×{w['scart']/p['scart']:.2f}・決済画面からの完了 ×{w['sdone']/p['sdone']:.2f}")
P(f"    Meta（同じキャンペーン {m['used']}本）: CPM {yen(m['cpm'][0])} → {yen(m['cpm'][1])}（×{m['cpm'][1]/m['cpm'][0]:.2f}）・クリック率 {m['ctr'][0]*100:.2f}% → {m['ctr'][1]*100:.2f}%（×{m['ctr'][1]/m['ctr'][0]:.2f}）・クリック1回 {m['cpc'][0]:.0f} → {m['cpc'][1]:.0f}円（×{m['cpc'][1]/m['cpc'][0]:.2f}）")
for tag, ds in (('最初の日 06-04（木）', ['2026-06-04']), ('2日目 06-05（金）', ['2026-06-05'])):
    a, b_ = agg6(ds), agg6([sh(d, -7) for d in ds])
    P(f"    {tag} ↔ 1週前: 売上 {yen(b_['net'])} → {yen(a['net'])}・注文 {b_['ord']} → {a['ord']}・売上÷広告費 {b_['roas']:.2f} → {a['roas']:.2f}・social の買う率 {b_['scvr']*100:.2f}% → {a['scvr']*100:.2f}%")
P()
P('■ ⑧ セールの最初の日（その日 ↔ 1週前の同じ曜日）')
for nm, d in (('Amazon プライムデー 先行の初日', '2026-07-07'), ('Amazon プライムデー 本セールの初日', '2026-07-10'), ('楽天スーパーSALE 9月 の初日（20時開始）', '2026-09-04'), ('楽天スーパーSALE 9月 の2日目', '2026-09-05'),
              ('Amazon プライム感謝祭 先行の初日', '2026-10-13'), ('Amazon プライム感謝祭 本セールの初日', '2026-10-16'), ('Amazon ブラックフライデー 先行の初日', '2026-11-27'), ('Amazon ブラックフライデー 本セールの初日', '2026-11-30')):
    w, p = agg([d]), agg([sh(d, -7)])
    P(f"  {nm} {d[5:]}（{'月火水木金土日'[D(d).weekday()]}）: 売上 {yen(p['net'])} → {yen(w['net'])}（×{w['net']/p['net']:.2f}）・注文 {p['ord']} → {w['ord']}・売上÷広告費 {p['roas']:.2f} → {w['roas']:.2f}（×{w['roas']/p['roas']:.2f}）・social の買う率 {p['scvr']*100:.2f}% → {w['scvr']*100:.2f}%")
firsts = ['2026-07-07', '2026-07-10', '2026-09-04', '2026-10-13', '2026-10-16', '2026-11-27', '2026-11-30']
fr = [math.log(agg([d])['roas'] / agg([sh(d, -7)])['roas']) for d in firsts]
ov = [math.log(agg([d])['roas'] / agg([sh(d, -7)])['roas']) for d in ALLD if sh(d, -7) >= ALLD[0] and d not in sale_days and sh(d, -7) not in sale_days]
sdv = st.stdev(ov)
P(f"  初日 7回（+楽天6月 06-04 は ⑦）の 売上÷広告費「その日 ÷ 1週前」の平均 ×{math.exp(st.mean(fr)):.2f}。ふだんの日（{len(ov)}日）は 平均 ×{math.exp(st.mean(ov)):.2f}・1日のぶれ ±{(math.exp(sdv)-1)*100:.0f}% → 7回の平均のぶれ ±{(math.exp(sdv/math.sqrt(7))-1)*100:.0f}%・差は {(st.mean(fr)-st.mean(ov))/(sdv/math.sqrt(7)):+.1f}σ")
open(W + 'sale_rev_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# 初日 8回（楽天6月の 06-04 を含む）のうち、1週前より低かった回数。ふだんの日が 1週前より低い割合を使って、偶然で起きる割合を出す
out = open(W + 'sale_rev_1203.txt', encoding='utf-8').read().rstrip('\n').split('\n')
r64 = agg6(['2026-06-04'])['roas'] / agg6(['2026-05-28'])['roas']
allf = [math.exp(x) for x in fr] + [r64]; low = sum(1 for x in allf if x < 1); pl = sum(1 for x in ov if x < 0) / len(ov)
pb = sum(math.comb(len(allf), k) * pl ** k * (1 - pl) ** (len(allf) - k) for k in range(low, len(allf) + 1))
P(f"  初日 {len(allf)}回のうち 売上÷広告費 が1週前より低かったのは {low}回（平均 ×{math.exp(st.mean([math.log(x) for x in allf])):.2f}）。ふだんの日が1週前より低い割合は {pl*100:.0f}% → {low}回以上になるのは {pb*100:.0f}%")
# 2日目以降（初日を除いたセールの日）
rest = [d for d in allw if d not in firsts]
rr = [math.log(agg([d])['roas'] / agg([sh(d, -7)])['roas']) for d in rest]
P(f"  初日を除いたセールの日 {len(rest)}日の「その日 ÷ 1週前」の平均 ×{math.exp(st.mean(rr)):.2f}（ふだんの日 ×{math.exp(st.mean(ov)):.2f}・差は {(st.mean(rr)-st.mean(ov))/math.sqrt(st.variance(rr)/len(rr)+st.variance(ov)/len(ov)):+.1f}σ）")
open(W + 'sale_rev_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
