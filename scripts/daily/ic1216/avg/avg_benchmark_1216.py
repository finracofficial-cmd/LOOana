# -*- coding: utf-8 -*-
"""12/16 21時台 ユーザー「広告ごとの昔↔今だけでなく、サイト全体の平均何%という指標も大事では？
昔の水準が平均よりかなり高かったら、改善の見込みはあまり無いのでは？」
data/daily/daily_ad_video.csv（4/1〜12/15・広告ごと日ごと）だけで数える。新しい取得なし。"""
import csv, re, math, collections, datetime, statistics as st
D = lambda s: datetime.date.fromisoformat(s)
rows = list(csv.DictReader(open('../../../../data/daily/daily_ad_video.csv', encoding='utf-8')))
def prod(c):
    c = c.replace('　', ' ').strip()
    c = re.sub(r'\s*[vVｖ]\d+(-\d+)?$', '', c).strip()
    if c.startswith('カタログ全部'): return 'カタログ全部（テスト）'
    if c == 'スマートノーズ': return 'スマートノーズEMS美顔器'
    return c
for r in rows:
    r['d'] = D(r['date']); r['p'] = prod(r['campaign'])
    for k in ('cost', 'imp', 'link_clicks', 'video_3s'): r[k] = float(r[k] or 0)
END = max(r['d'] for r in rows)
out = []; P = out.append
def agg(rs):
    c = sum(r['cost'] for r in rs); i = sum(r['imp'] for r in rs); k = sum(r['link_clicks'] for r in rs); v = sum(r['video_3s'] for r in rs)
    return c, i, k, v
def fmt(c, i, k, v):
    return f"見せる値段 {c/i*1000:,.0f}円｜クリック率 {k/i:.2%}｜1人呼ぶ値段 {c/k:.0f}円｜3秒まで見た {v/i:.1%}｜見た人が押す {k/v:.1%}" if k and v else '—'
store_day = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
for r in rows:
    a = store_day[r['d']]; a[0] += r['cost']; a[1] += r['imp']; a[2] += r['link_clicks']; a[3] += r['video_3s']
def store(a, b):
    t = [0.0] * 4
    d = a
    while d <= b:
        for j in range(4): t[j] += store_day[d][j] if d in store_day else 0
        d += datetime.timedelta(days=1)
    return t

P('■ ① サイト全体の平均（全部の広告を足した数字）')
for nm, a, b in [('5月', '2026-05-01', '2026-05-31'), ('7月', '2026-07-01', '2026-07-31'), ('9月', '2026-09-01', '2026-09-30'), ('10月', '2026-10-01', '2026-10-31'), ('11月', '2026-11-01', '2026-11-30'), ('直近14日 12/02〜12/15', '2026-12-02', '2026-12-15')]:
    P(f"  {nm}｜" + fmt(*store(D(a), D(b))))
NOW_A, NOW_B = D('2026-12-02'), D('2026-12-15')
S_now = store(NOW_A, NOW_B); s_ctr = S_now[2] / S_now[1]; s_cpc = S_now[0] / S_now[2]; s_cpm = S_now[0] / S_now[1] * 1000; s_v3 = S_now[2] / S_now[3]

P(''); P('■ ② 直近14日・広告セットごと（サイト平均との比）: クリック率は平均と比べられるか')
by = collections.defaultdict(list)
for r in rows:
    if NOW_A <= r['d'] <= NOW_B: by[(r['campaign'], r['adset'])].append(r)
tab = []
for k, rs in by.items():
    c, i, kk, v = agg(rs)
    if kk < 150: continue
    tab.append((c / kk, k, c, i, kk, v))
tab.sort()
P('  広告セット｜クリック率（平均比）｜見せる値段（平均比）｜1人呼ぶ値段（平均比）｜見た人が押す')
for cpc, k, c, i, kk, v in tab:
    P(f"  {k[1]}｜{kk/i:.2%}（×{kk/i/s_ctr:.2f}）｜{c/i*1000:,.0f}円（×{c/i*1000/s_cpm:.2f}）｜{cpc:.0f}円（×{cpc/s_cpc:.2f}）｜{(kk/v if v else 0):.1%}")
ct = [t[4] / t[3] for t in tab]; cp = [t[0] for t in tab]; cm = [t[2] / t[3] * 1000 for t in tab]
P(f"  サイト平均: クリック率 {s_ctr:.2%}・見せる値段 {s_cpm:,.0f}円・1人呼ぶ値段 {s_cpc:.0f}円・見た人が押す {s_v3:.1%}")
P(f"  開き（最大÷最小）: クリック率 ×{max(ct)/min(ct):.1f}｜見せる値段 ×{max(cm)/min(cm):.1f}｜1人呼ぶ値段 ×{max(cp)/min(cp):.1f}")
def corr(x, y):
    mx, my = st.mean(x), st.mean(y); sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else float('nan')
P(f"  広告セットどうしの相関（対数）: クリック率 ↔ 見せる値段 {corr([math.log(a) for a in ct], [math.log(a) for a in cm]):+.2f}（クリック率が高い広告は見せる値段も高い）")
# 4/1 以降の 広告×月（300クリック以上）でも
um = collections.defaultdict(list)
for r in rows: um[(r['p'], r['adset'], r['ad'], r['date'][:7])].append(r)
xs, ys = [], []
for k, rs in um.items():
    c, i, kk, v = agg(rs)
    if kk >= 300 and k[0] != 'カタログ全部（テスト）': xs.append(math.log(kk / i)); ys.append(math.log(c / i * 1000))
P(f"  4/1〜の 広告×月（300クリック以上・{len(xs)}個）でも: クリック率 ↔ 見せる値段 {corr(xs, ys):+.2f}")

# 広告ごとの日次の列
ads = collections.defaultdict(dict)
for r in rows:
    a = ads[(r['p'], r['adset'], r['ad'])].setdefault(r['d'], [0.0, 0.0, 0.0, 0.0])
    a[0] += r['cost']; a[1] += r['imp']; a[2] += r['link_clicks']; a[3] += r['video_3s']
def win(series, a, b):
    t = [0.0] * 4
    for d, v in series.items():
        if a <= d <= b:
            for j in range(4): t[j] += v[j]
    return t
def best14(series, until=None, minclk=300):
    ds = sorted(d for d in series if until is None or d < until)
    best = None
    for d0 in ds:
        t = win(series, d0, d0 + datetime.timedelta(days=13))
        if until and d0 + datetime.timedelta(days=13) >= until: continue
        if t[2] >= minclk and t[1] > 0:
            ctr = t[2] / t[1]
            if best is None or ctr > best[0]: best = (ctr, d0, t)
    return best

P(''); P('■ ③ 「いちばん押された14日」は、その広告にとってどのくらい特別な数字か（56日以上・2,000クリック以上の広告）')
res = []
for k, se in ads.items():
    if k[0] == 'カタログ全部（テスト）': continue
    ds = sorted(se); tot = win(se, ds[0], ds[-1])
    if len(ds) < 56 or tot[2] < 2000: continue
    b = best14(se)
    if not b: continue
    last = win(se, ds[-1] - datetime.timedelta(days=13), ds[-1])
    if last[2] < 100: continue
    sb = store(b[1], b[1] + datetime.timedelta(days=13)); sl = store(ds[-1] - datetime.timedelta(days=13), ds[-1])
    # いちばん押された14日のあと、その 9割以上に戻った14日があるか（いったん 8割未満に落ちたあと）
    dropped = False; back = False
    for d0 in ds:
        if d0 <= b[1] + datetime.timedelta(days=13): continue
        t = win(se, d0, d0 + datetime.timedelta(days=13))
        if t[2] < 300 or d0 + datetime.timedelta(days=13) > ds[-1]: continue
        r_ = t[2] / t[1] / b[0]
        if r_ < 0.8: dropped = True
        elif dropped and r_ >= 0.9: back = True
    res.append(dict(k=k, n=len(ds), best=b[0], bestday=(b[1] - ds[0]).days, life=tot[2] / tot[1], last=last[2] / last[1],
                    best_rel=b[0] / (sb[2] / sb[1]), last_rel=(last[2] / last[1]) / (sl[2] / sl[1]),
                    best_cpc=b[2][0] / b[2][2], best_cpc_rel=(b[2][0] / b[2][2]) / (sb[0] / sb[2]),
                    last_cpc=last[0] / last[2], last_cpc_rel=(last[0] / last[2]) / (sl[0] / sl[2]), dropped=dropped, back=back, end=ds[-1]))
P(f"  対象 {len(res)}本")
med = lambda xs: st.median(xs)
P(f"  いちばん押された14日 ÷ その広告の通算のクリック率: 真ん中 ×{med([r['best']/r['life'] for r in res]):.2f}（下から4分の1 ×{st.quantiles([r['best']/r['life'] for r in res], n=4)[0]:.2f}・上から4分の1 ×{st.quantiles([r['best']/r['life'] for r in res], n=4)[2]:.2f}）")
P(f"  いちばん押された14日が始まったのは出して何日目か: 真ん中 {med([r['bestday'] for r in res]):.0f}日目・出して21日以内 {sum(1 for r in res if r['bestday'] <= 21)}/{len(res)}本")
P(f"  最後の14日 ÷ いちばん押された14日: 真ん中 ×{med([r['last']/r['best'] for r in res]):.2f}")
dr = [r for r in res if r['dropped']]
P(f"  いったん 8割未満に落ちた {len(dr)}本のうち、同じ広告のまま 9割以上に戻った14日があったのは {sum(1 for r in dr if r['back'])}本")
P(f"  いちばん押された14日のクリック率 ÷ その時のサイト平均: 真ん中 ×{med([r['best_rel'] for r in res]):.2f}｜最後の14日 ÷ その時のサイト平均: 真ん中 ×{med([r['last_rel'] for r in res]):.2f}")
P(f"  1人呼ぶ値段では: いちばん押された14日 ÷ サイト平均 真ん中 ×{med([r['best_cpc_rel'] for r in res]):.2f}｜最後の14日 ÷ サイト平均 ×{med([r['last_cpc_rel'] for r in res]):.2f}")
P('  いま配信中の広告（12/15 に配信あり）:')
P('  広告｜いちばん押された14日（その時のサイト平均の何倍・出して何日目）｜直近14日（サイト平均の何倍）｜1人呼ぶ値段: いちばんの時（平均の何倍）→ 直近（平均の何倍）')
for r in sorted(res, key=lambda r: -r['best'] / r['last']):
    if r['end'] == END:
        P(f"  {r['k'][1]} {r['k'][2]}｜{r['best']:.2%}（×{r['best_rel']:.2f}・{r['bestday']}日目）｜{r['last']:.2%}（×{r['last_rel']:.2f}）｜{r['best_cpc']:.0f}円（×{r['best_cpc_rel']:.2f}）→ {r['last_cpc']:.0f}円（×{r['last_cpc_rel']:.2f}）")

P(''); P('■ ④ 同じ商品に後から出した広告（新しい動画・出し直し）は、どこまで行ったか')
P('  対象: 商品の最初の広告から21日以上あとに始まり、最初の14日に100クリック以上あった広告。前の広告＝その直前14日にその商品で配信していた広告の合計（100クリック以上）')
prods = collections.defaultdict(dict)
for k, se in ads.items(): prods[k[0]][k] = se
cases = []
for p, am in prods.items():
    if p == 'カタログ全部（テスト）': continue
    first = min(min(se) for se in am.values())
    pser = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    for se in am.values():
        for d, v in se.items():
            for j in range(4): pser[d][j] += v[j]
    for k, se in am.items():
        s0 = min(se)
        if (s0 - first).days < 21: continue
        new = win(se, s0, s0 + datetime.timedelta(days=13))
        if new[2] < 100: continue
        # 前の広告（この広告を除く）の直前の配信14日
        others = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
        for k2, se2 in am.items():
            if k2 == k: continue
            for d, v in se2.items():
                if d < s0:
                    for j in range(4): others[d][j] += v[j]
        if not others: continue
        od = sorted(others)[-14:]
        inc = [sum(others[d][j] for d in od) for j in range(4)]
        if inc[2] < 100: continue
        b = best14(dict(others))
        sn = store(s0, s0 + datetime.timedelta(days=13)); si = store(od[0], od[-1])
        cases.append(dict(p=p, k=k, s0=s0, gap=(s0 - od[-1]).days, new_ctr=new[2] / new[1], inc_ctr=inc[2] / inc[1], best=b[0] if b else None,
                          new_cpc=new[0] / new[2], inc_cpc=inc[0] / inc[2], new_clk=new[2],
                          st_new_ctr=sn[2] / sn[1], st_inc_ctr=si[2] / si[1], st_new_cpc=sn[0] / sn[2], st_inc_cpc=si[0] / si[2],
                          new_v3=(new[2] / new[3] if new[3] else None), inc_v3=(inc[2] / inc[3] if inc[3] else None)))
P(f"  対象 {len(cases)}本（{len(set(c['p'] for c in cases))}商品）")
r1 = [c['new_ctr'] / c['inc_ctr'] for c in cases]
r1a = [(c['new_ctr'] / c['st_new_ctr']) / (c['inc_ctr'] / c['st_inc_ctr']) for c in cases]
cb = [c for c in cases if c['best']]
r2 = [c['new_ctr'] / c['best'] for c in cb]
r3 = [c['new_cpc'] / c['inc_cpc'] for c in cases]
r3a = [(c['new_cpc'] / c['st_new_cpc']) / (c['inc_cpc'] / c['st_inc_cpc']) for c in cases]
q = lambda xs: st.quantiles(xs, n=4)
P(f"  新しい広告のクリック率 ÷ 直前の広告: 真ん中 ×{med(r1):.2f}（4分の1 ×{q(r1)[0]:.2f}〜×{q(r1)[2]:.2f}）・上回った {sum(1 for x in r1 if x > 1)}/{len(r1)}本・1.2倍以上 {sum(1 for x in r1 if x >= 1.2)}本")
P(f"  　同じ時期のサイト平均の動きを差し引くと: 真ん中 ×{med(r1a):.2f}・上回った {sum(1 for x in r1a if x > 1)}/{len(r1a)}本")
P(f"  新しい広告のクリック率 ÷ その商品のそれまでの「いちばん押された14日」（{len(cb)}本）: 真ん中 ×{med(r2):.2f}・9割以上に届いた {sum(1 for x in r2 if x >= 0.9)}本・超えた {sum(1 for x in r2 if x > 1)}本")
P(f"  新しい広告の1人呼ぶ値段 ÷ 直前の広告: 真ん中 ×{med(r3):.2f}・安くなった {sum(1 for x in r3 if x < 1)}/{len(r3)}本・1割以上安い {sum(1 for x in r3 if x <= 0.9)}本（サイト平均の動きを差し引くと 真ん中 ×{med(r3a):.2f}・安くなった {sum(1 for x in r3a if x < 1)}本）")
# ユーザーの見立て: 直前の広告がサイト平均より悪いほど、新しい広告で良くなるか
P('  直前の広告の1人呼ぶ値段がサイト平均の何倍だったかで分ける（サイト平均の動きを差し引いた比）:')
for nm, lo, hi in [('平均より安い（〜×0.9）', 0, 0.9), ('平均並み（×0.9〜1.2）', 0.9, 1.2), ('平均より高い（×1.2〜）', 1.2, 99)]:
    g = [c for c in cases if lo <= c['inc_cpc'] / c['st_inc_cpc'] < hi]
    if not g: P(f"    {nm}: 0本"); continue
    y = [(c['new_cpc'] / c['st_new_cpc']) / (c['inc_cpc'] / c['st_inc_cpc']) for c in g]
    P(f"    {nm}: {len(g)}本｜新しい広告の1人呼ぶ値段 ÷ 直前 真ん中 ×{med(y):.2f}｜安くなった {sum(1 for v in y if v < 1)}本・1割以上安い {sum(1 for v in y if v <= 0.9)}本")
x = [math.log(c['inc_cpc'] / c['st_inc_cpc']) for c in cases]; y = [math.log(v) for v in r3a]
P(f"    相関（直前の広告の平均比 ↔ 新しい広告での変化）{corr(x, y):+.2f}（マイナス＝平均より高かった広告ほど、新しい広告で安くなった。ただし直前の数字のぶれの分だけ、この相関は強めに出る）")
P('  9/1 以降に始まったもの（商品｜広告｜始まり｜新しい広告のクリック率 ÷ 直前｜÷ いちばん押された14日｜1人呼ぶ値段 新 ↔ 直前）:')
for c in sorted(cases, key=lambda c: c['s0']):
    if c['s0'] >= D('2026-09-01'):
        bb = f"×{c['new_ctr']/c['best']:.2f}" if c['best'] else '—'
        P(f"    {c['p']}｜{c['k'][1]} {c['k'][2]}｜{c['s0'].isoformat()[5:]}｜{c['new_ctr']:.2%} ÷ {c['inc_ctr']:.2%} ＝ ×{c['new_ctr']/c['inc_ctr']:.2f}｜{bb}｜{c['new_cpc']:.0f}円 ↔ {c['inc_cpc']:.0f}円（{c['new_clk']:.0f}クリック）")

P(''); P('■ ⑤ 新しく出した広告の「ふつう」（商品の最初の広告も含む・最初の14日に150クリック以上）')
firsts = []
for k, se in ads.items():
    if k[0] == 'カタログ全部（テスト）': continue
    s0 = min(se); t = win(se, s0, s0 + datetime.timedelta(days=13))
    if t[2] >= 150: firsts.append((s0, t, k))
for nm, a, b in [('4〜6月', '2026-04-01', '2026-06-30'), ('7〜8月', '2026-07-01', '2026-08-31'), ('9〜10月', '2026-09-01', '2026-10-31'), ('11/1〜12/15', '2026-11-01', '2026-12-15')]:
    g = [f for f in firsts if D(a) <= f[0] <= D(b)]
    if len(g) < 4: continue
    ctr = [f[1][2] / f[1][1] for f in g]; cpc = [f[1][0] / f[1][2] for f in g]; v3 = [f[1][2] / f[1][3] for f in g if f[1][3]]
    P(f"  {nm}に始まった {len(g)}本: クリック率 真ん中 {med(ctr):.2%}（4分の1 {q(ctr)[0]:.2%}〜{q(ctr)[2]:.2%}）｜1人呼ぶ値段 真ん中 {med(cpc):.0f}円（{q(cpc)[0]:.0f}〜{q(cpc)[2]:.0f}円）｜見た人が押す 真ん中 {med(v3):.1%}（{q(v3)[0]:.1%}〜{q(v3)[2]:.1%}）")
P(''); P('■ ⑥ 追記')
nc = [r for r in rows if NOW_A <= r['d'] <= NOW_B and r['p'] != 'カタログ全部（テスト）']
c, i, kk, v = agg(nc)
P(f"  直近14日・カタログ全部（テスト）を除く: 見せる値段 {c/i*1000:,.0f}円・クリック率 {kk/i:.2%}・1人呼ぶ値段 {c/kk:.0f}円・3秒まで見た {v/i:.1%}・見た人が押す {kk/v:.1%}")
for nm, a0 in [('9/1 以降', '2026-09-01'), ('11/1 以降', '2026-11-01')]:
    g = [x for x in cases if x['s0'] >= D(a0)]
    ch = [x for x in g if x['new_cpc'] < x['inc_cpc']]
    P(f"  ④のうち {nm}に始まった {len(g)}本: 直前の広告より安く呼べた {len(ch)}本（{'・'.join(x['k'][1] + ' ' + x['k'][2] + '〔%.0f→%.0f円〕' % (x['inc_cpc'], x['new_cpc']) for x in ch)}）｜クリック率が上回った {sum(1 for x in g if x['new_ctr'] > x['inc_ctr'])}本")
P('  いまの広告セット（直近14日・150クリック以上）を、1人呼ぶ値段のサイト平均比で分ける:')
for nm, lo, hi in [('平均より1割以上安い', 0, 0.9), ('平均並み（×0.9〜1.2）', 0.9, 1.2), ('平均より2割以上高い', 1.2, 99)]:
    P(f"    {nm}: " + '・'.join(f"{k[1]} {cpc:.0f}円" for cpc, k, c_, i_, kk_, v_ in tab if lo <= cpc / s_cpc < hi and k[1] != 'カタログ全部（テスト）'))
open('avg_benchmark_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
