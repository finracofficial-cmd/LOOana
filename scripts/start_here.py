# -*- coding: utf-8 -*-
"""「どこから手をつけるか」の表（2026-12-11 ユーザー「購入割合含めて、これみればどこから手をつけていいかわかるよね、というのを毎回レポートの時に」）。

使い方:  python3 scripts/start_here.py <昨日 YYYY-MM-DD> <出力ファイル>
いる物:  scripts/daily/w<MMDD>.py（その日の定例の積み直し）・data/daily/daily_ad_video.csv・data/daily/daily_utm_content.csv・data/budget-snapshots.csv

考え方（1本の式）:
  倍率 ＝ 来た1人から残る粗利 ÷ 1人呼ぶ値段
  1人呼ぶ値段 ＝ 1,000回見せる値段 ÷（クリック率 × 10）
  来た1人から残る粗利 ＝ 来た100人の注文 ÷ 100 × 1注文の粗利
  → 倍率を決めるのは 4つ: 見せる値段・クリック率（押す人）・来た100人の注文（買う人）・1注文の粗利。
今の14日を、その広告セットの前の28日と比べ、倍率を下げた要素のうち偶然を超えて動いたものから「手をつける所」を決める。
  クリック率 → 動画（② 3秒まで見た割合が落ちた＝出だし／③ 見た人が押す割合が落ちた＝中身）
  来た100人の注文 → ページ・決済（来た人が買わない）
  見せる値段 → 相場（動画では直しにくい）→ 予算の基準で
  1注文の粗利 → まとめ買い・1注文の額
注文は印（utm_content＝広告ID）つきだけ。印の無い注文の分は、商品ごとに全部の粗利に合わせて割り戻す（来た1人から残る粗利）。"""
import io, contextlib, collections, csv, datetime, math, os, sys
ROOT = __file__.rsplit('/scripts/', 1)[0] + '/'
END = sys.argv[1]; OUT = sys.argv[2]
e = datetime.date.fromisoformat(END)
def span(last, n): return [(last - datetime.timedelta(days=i)).isoformat() for i in range(n - 1, -1, -1)]
CUR = span(e, 14); PREV = span(e - datetime.timedelta(days=14), 28)
g = {}
os.chdir(ROOT)
with contextlib.redirect_stdout(io.StringIO()): exec(open(f'scripts/daily/w{e:%m%d}.py').read(), g)
agg, WIN = g['agg'], g['WIN']
assert CUR[-1] in g['ALLD'], 'w の積み直しに昨日が入っていない'
# キャンペーン → 商品（売上の表の名前）
C2P = {}
for p, c in g['MAP'].items(): C2P[c] = p
for p, cs in g['MULTI'].items():
    for c in cs: C2P[c] = p
def prod(c): return C2P.get(c, c)
# Meta（広告セット×日）と 広告ID → 広告セット
M = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
AID = {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] < PREV[0] or r['date'] > END: continue
    x = M[(r['campaign'], r['adset'])][r['date']]
    x[0] += int(r['cost']); x[1] += int(r['imp']); x[2] += int(r['link_clicks']); x[3] += int(r['video_3s'])
    AID[r['ad_id']] = (r['campaign'], r['adset'])
# Meta の ID とは違う番号で印が入る広告（確かめた分）。主＝-sab でない方
ALIAS = {'52575817432012': ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), '52575817434812': ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'),
         '52585522589612': ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), '52585522590812': ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'),
         '52592442991012': ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu2'),   # 12/12 18:17 に足した sabu2 の広告（Meta の広告ID 52592441998612）。来訪の印はこの番号で入っている（12/12 adfun・変更履歴の配信開始の番号）
         '52594100228212': ('ホットビューラー', 'ホットビューラー'),   # 12/21 の配信開始の番号（Meta の広告ID 52594099333012）。12/22 の注文1件がこの番号で入った
         '52592441918612': ('快適マジックインソール v4', '快適マジックインソール v4')}   # 12/12 18:05 の v4 の配信開始の番号（来訪の印は Meta の広告ID 52592441284412 で入っている。念のため）
# 印つきの注文（広告セット×日）
U = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
CAMP = {}
rows = [r for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')) if PREV[0] <= r['date'] <= END]
assert any(r['date'] == END for r in rows), 'daily_utm_content.csv に昨日の行がない（utm_append.py を先に）'
for r in rows:
    k = AID.get(r['utm_content']) or ALIAS.get(r['utm_content'])
    if k: CAMP[r['utm_campaign']] = k[0]
lost = 0
for r in rows:
    k = AID.get(r['utm_content']) or ALIAS.get(r['utm_content'])
    if not k and r['utm_campaign'] in CAMP:   # 同じキャンペーンで広告セットが1つだけならそこへ
        sets = {s for (c, s) in M if c == CAMP[r['utm_campaign']]}
        if len(sets) == 1: k = (CAMP[r['utm_campaign']], sets.pop())
    if not k:
        if r['utm_content'] not in ('', 'Facebook_UA', 'link_in_bio', 'sag_organic'): lost += int(r['orders'])
        continue
    x = U[k][r['date']]; x[0] += int(r['orders']); x[1] += int(r['gross']) - int(r['disc'])
HIST = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] > END: continue
    x = HIST[(r['campaign'], r['adset'])][r['date']]; x[0] += int(r['imp']); x[1] += int(r['link_clicks']); x[2] += int(r['cost'])
def best_ctr(k, n=14, minclk=300):
    ds = sorted(HIST[k]); b = None
    if not ds: return None
    d0, d1 = datetime.date.fromisoformat(ds[0]), datetime.date.fromisoformat(ds[-1])
    while d0 + datetime.timedelta(days=n - 1) <= d1:
        w = [(d0 + datetime.timedelta(days=i)).isoformat() for i in range(n)]
        i_ = sum(HIST[k].get(d, [0, 0])[0] for d in w); c_ = sum(HIST[k].get(d, [0, 0])[1] for d in w)
        if c_ >= minclk and i_ and (b is None or c_ / i_ > b[0]): b = (c_ / i_, w[0], w[-1])
        d0 += datetime.timedelta(days=1)
    return b
def win_cpm(k, d0, d1):
    w = [d for d in HIST[k] if d0 <= d <= d1]; i_ = sum(HIST[k][d][0] for d in w); c_ = sum(HIST[k][d][2] for d in w)
    return 1000 * c_ / i_ if i_ else 0
BUD = collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')): BUD[r['adset']] = int(r['daily_budget'])
def tot(dd, days, n): return [sum(dd.get(d, [0] * n)[i] for d in days) for i in range(n)]
def stats(key, days):
    c, i, k, v = tot(M[key], days, 4); o, s = tot(U[key], days, 2)
    return dict(cost=c, imp=i, clk=k, v3=v, o=o, s=s)
# 商品ごとの粗利（全部の注文）と、印つきの売上の割合 → 印の無い注文の分を割り戻す
def pgp(p, days):
    k = 'sh' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return N.get(p, 0) - K.get(p, 0), N.get(p, 0)
keys = [k for k in M if k[0] != 'カタログ全部（テスト）' and BUD.get(k[1], 0) > 0 and sum(M[k].get(d, [0])[0] for d in CUR[-3:]) > 0]
byp = collections.defaultdict(list)
for k in keys: byp[prod(k[0])].append(k)
CURS, PREVS, START, W7 = {}, {}, {}, {}
for p, ks in byp.items():
    allk = [kk for kk in M if prod(kk[0]) == p]   # 止めた広告セットも商品の分母に入れる
    for k in ks:   # 今の出稿の始まり: 昨日からさかのぼり、広告費の無い日が3日続いた所の次の日（出し直しは出し直した日）
        d_, gap, st_ = e, 0, END
        while d_.isoformat() >= PREV[0]:
            if M[k].get(d_.isoformat(), [0])[0] > 0: st_, gap = d_.isoformat(), 0
            else:
                gap += 1
                if gap >= 3: break
            d_ -= datetime.timedelta(days=1)
        START[(p, k)] = st_
    for lab, days in (('cur', CUR), ('prev', PREV), ('w7', CUR[-7:])):
        gp, net = pgp(p, days)
        S = {kk: stats(kk, days) for kk in allk}
        us = sum(x['s'] for x in S.values()); clk = sum(x['clk'] for x in S.values())
        for k in ks:
            x = S[k]; x['ratio_m'] = gp / net if net else 0
            x['scale'] = (gp / (us * x['ratio_m'])) if us and x['ratio_m'] else 1.0   # 全部の粗利 ÷ 印つきの粗利
            x['gpc'] = (x['s'] * x['ratio_m'] * x['scale'] / x['clk']) if x['clk'] and x['o'] >= 20 else (gp / clk if clk else 0)
            x['gpo'] = x['s'] * x['ratio_m'] / x['o'] if x['o'] else 0
            {'cur': CURS, 'prev': PREVS, 'w7': W7}[lab][(p, k)] = x
    # 今の14日の途中から出した広告セットは、出してからの前半と後半で比べる
    for k in ks:
        st_ = START[(p, k)]
        if st_ > PREV[-1]:
            run = [d for d in CUR if d >= st_]
            if len(run) >= 10:
                h = len(run) // 2; gp1, n1 = pgp(p, run[:h]); x = stats(k, run[:h]); x['ratio_m'] = gp1 / n1 if n1 else 0
                x['gpo'] = x['s'] * x['ratio_m'] / x['o'] if x['o'] else 0; x['half'] = (run[:h], run[h:])
                PREVS[(p, k)] = x
                y = stats(k, run[h:]); gp2, n2 = pgp(p, run[h:]); y['ratio_m'] = gp2 / n2 if n2 else 0; y['gpo'] = y['s'] * y['ratio_m'] / y['o'] if y['o'] else 0
                CURS[(p, k)]['late'] = y
            else:
                PREVS.pop((p, k), None)
# サイト平均の1人呼ぶ値段（今の14日・全部の広告の 広告費 ÷ クリック。2026-12-16 ユーザー「サイト全体の平均という指標も大事」→ クリック率ではなく1人呼ぶ値段で比べる）
_sc = sum(M[kk].get(d, [0, 0, 0, 0])[0] for kk in M for d in CUR); _sk = sum(M[kk].get(d, [0, 0, 0, 0])[2] for kk in M for d in CUR)
_si = sum(M[kk].get(d, [0, 0, 0, 0])[1] for kk in M for d in CUR)
SITE = _sc / _sk if _sk else 0; SITE_CPM = _sc / _si * 1000 if _si else 0; SITE_CTR = _sk / _si * 100 if _si else 0
HIGH = 1.2   # サイト平均のこの倍以上＝新しい動画で安く呼べる見込みがある側（直前の広告が平均の ×1.2 以上だった27本は 18本が安くなった・真ん中 ×0.87／平均並み以下の28本は 6本・ic1216/avg/avg_benchmark_1216.txt）
import re
def name(p, k):
    c = k[0]
    if len(byp[p]) > 1: return f'{p}（主）' if k[1] == c else k[1]
    if c == p: return p
    m_ = re.search(r'\s*[vV](\d+)$', c)
    return f'{p} v{m_.group(1)}' if m_ else c
out = []
def P(s=''): out.append(s)
P(f'■ どこから手をつけるか（{END} の時点・今 {CUR[0][5:]}〜{CUR[-1][5:]} の14日 ↔ その前の28日 {PREV[0][5:]}〜{PREV[-1][5:]}）')
P('  式: 倍率 ＝ 来た1人から残る粗利 ÷ 1人呼ぶ値段／1人呼ぶ値段 ＝ 見せる値段 ÷（クリック率×10）／残る粗利 ＝ 来た100人の注文 × 1注文の粗利 ÷ 100')
P(f'  サイト平均（今の14日・全部の広告）: 見せる値段 {SITE_CPM:,.0f}円・クリック率 {SITE_CTR:.2f}%・1人呼ぶ値段 {SITE:.0f}円。比べるのは1人呼ぶ値段（クリック率の平均は、見せる値段の高い相手ほど高く出るので物差しにしない）')
P('  広告セット｜日予算｜倍率｜見せる値段｜クリック率｜1人呼ぶ値段（サイト平均比）｜来た100人の注文｜1注文の粗利｜残る粗利｜目標の1人呼ぶ値段（1.5／1.69）｜前の28日から｜手をつける所')
lines = []; TGT = []; ROWS = []
for (p, k), x in CURS.items():
    q = PREVS.get((p, k)); y = x.get('late') or x
    cpm = x['cost'] / x['imp'] * 1000 if x['imp'] else 0; ctr = x['clk'] / x['imp'] * 100 if x['imp'] else 0; cpc = x['cost'] / x['clk'] if x['clk'] else 0
    pr = x['o'] / x['clk'] * 100 if x['clk'] else 0; m = x['gpc'] / cpc if cpc else 0
    t15, t169 = x['gpc'] / 1.5, x['gpc'] / 1.69
    move, act = '—', ''
    young = START[(p, k)] > CUR[-7]
    if q and not young and q['clk'] >= 150 and q['o'] >= 10 and y['clk'] >= 150:
        r_cpm = (y['cost'] / y['imp']) / (q['cost'] / q['imp']); r_ctr = (y['clk'] / y['imp']) / (q['clk'] / q['imp'])
        r_pr = (y['o'] / y['clk']) / (q['o'] / q['clk']) if q['o'] and y['o'] else 1; r_gpo = y['gpo'] / q['gpo'] if q['gpo'] and y['gpo'] else 1
        se_ctr = math.sqrt(1 / y['clk'] + 1 / q['clk']); se_pr = math.sqrt(1 / max(1, y['o']) + 1 / max(1, q['o']))
        c = {'見せる値段': (-math.log(r_cpm), abs(math.log(r_cpm)) > 0.10),
             'クリック率': (math.log(r_ctr), abs(math.log(r_ctr)) > 2 * se_ctr),
             '来た人の注文': (math.log(r_pr), abs(math.log(r_pr)) > 2 * se_pr),
             '1注文の粗利': (math.log(r_gpo), abs(math.log(r_gpo)) > max(0.10, se_pr))}
        move = ('出してから前半→後半: ' if 'half' in q else '') + f"見せる値段 ×{r_cpm:.2f}・クリック率 ×{r_ctr:.2f}・来た人の注文 ×{r_pr:.2f}・1注文の粗利 ×{r_gpo:.2f}"
        bad = sorted([(v, n_) for n_, (v, sig) in c.items() if sig and v < 0])
        if m >= 1.5: act = '予算: 上げてよい側（上げるかは毎朝の一覧で）'
        elif bad:
            n_ = bad[0][1]
            if n_ == 'クリック率':
                v2 = (y['v3'] / y['imp']) / (q['v3'] / q['imp']) if q['v3'] and y['v3'] else 1; v3 = (y['clk'] / y['v3']) / (q['clk'] / q['v3']) if q['v3'] and y['v3'] else 1
                part = '出だし' if v2 < v3 else '中身'
                act = f'動画（押す人が減った・{part}を変える｜3秒まで見た ×{v2:.2f}・見た人が押す ×{v3:.2f}）'
            elif n_ == '来た人の注文': act = 'ページ・決済（来た人が買わなくなった）'
            elif n_ == '見せる値段': act = '相場（見せる値段が上がった・動画では直しにくい）→ 予算の基準で'
            else: act = 'まとめ買い・1注文の額（1注文の粗利が落ちた）'
        elif m >= 1.25: act = '様子見（どれもぶれの範囲）'
        else: act = '前から届いていない → 予算の基準で（下げる・止める）'
    else:
        act = ('出して7日以内 → 新商品の基準で' if young else '数が少なく比べられない → 予算の基準で') if m < 1.5 else '予算: 上げてよい側（数は少ない）'
    TGT.append((cpc / t169 if t169 else 9, (p, k), cpm, ctr, x['gpc']))
    z = W7.get((p, k)); m7 = (z['gpc'] / (z['cost'] / z['clk'])) if z and z['clk'] and z['cost'] else 0
    cpm7 = z['cost'] / z['imp'] * 1000 if z and z['imp'] else 0; ctr7 = z['clk'] / z['imp'] * 100 if z and z['imp'] else 0; cpc7 = z['cost'] / z['clk'] if z and z['clk'] else 0
    ROWS.append(dict(rel=(cpc / SITE if SITE and cpc else 0), cpm7=cpm7, ctr7=ctr7, cpc7=cpc7, p=p, k=k, name=name(p, k), m=m, m7=m7, cpm=cpm, ctr=ctr, cpc=cpc, pr=pr, o=x['o'], t15=t15, t169=t169, move=move, act=act, young=young, gpc=x['gpc']))
    lines.append((cpc / t169 if t169 else 9, f"  {name(p, k)}｜{BUD.get(k[1], 0):,}円｜{m:.2f}｜{cpm:,.0f}円｜{ctr:.2f}%｜{cpc:.0f}円（×{(cpc / SITE if SITE else 0):.2f}）｜{pr:.2f}件（{x['o']}件）｜{x['gpo']:,.0f}円｜{x['gpc']:.0f}円｜{t15:.0f}円／{t169:.0f}円｜{move}｜{act}", act))
for _, l, _a in sorted(lines): P(l)
P('')
P('■ 見せる値段を今のまま（固定）としたときの目標のクリック率')
P('  目標のクリック率(%) ＝ 見せる値段 × 目標の倍率 ÷（来た1人から残る粗利 × 10）。来た人の買い方と1注文の粗利も今のまま、と置いた目安')
P('  広告セット｜見せる値段（固定）｜残る粗利｜いまのクリック率｜目標 1.5｜目標 1.69｜いまの何倍（1.69）｜この広告セットがいちばん押された14日')
for sk, (p, k), cpm, ctr, gpc in sorted(TGT):
    if not gpc: P(f"  {name(p, k)}｜{cpm:,.0f}円｜まだ売れていない（残る粗利 0）＝目標は出せない"); continue   # 12/14: 出したばかりで注文0の広告セット（車用ヒートシートクッション）で割り算が止まったので足した
    n15, n169 = cpm * 1.5 / (gpc * 10), cpm * 1.69 / (gpc * 10); b = best_ctr(k)
    bb = f"{b[0]*100:.2f}%（{b[1][5:]}〜{b[2][5:]}）" if b else '—（14日分の数がない）'
    reach = '' if not b else ('＝届いたことがある' if b[0] * 100 >= n169 else '＝届いたことがない')
    P(f"  {name(p, k)}｜{cpm:,.0f}円｜{gpc:.0f}円｜{ctr:.2f}%｜{n15:.2f}%｜{n169:.2f}%｜×{n169/ctr:.2f}｜{bb}{reach}")
P('')
P('■ 手をつける所ごと（目標に近い順）')
grp = collections.OrderedDict((h, []) for h in ('予算: 上げてよい側', '動画', 'ページ・決済', 'まとめ買い', '相場', '前から届いていない', '様子見', '出して7日以内', '数が少なく'))
for _, l, a_ in sorted(lines):
    for h in grp:
        if a_.startswith(h): grp[h].append(l.split('｜')[0].strip()); break
for h, v in grp.items():
    if v: P(f'  {h}: ' + '・'.join(v))
P('')
P('■ 広告セットごとの戦略（倍率は来た人の買い方込み。安く呼べるかでは決めない）')
P(f'  ③（新しい動画）は 2026-12-17 から「倍率 1.5 未満 かつ 1人呼ぶ値段がサイト平均（{SITE:.0f}円）の ×{HIGH} 以上」。いちばん押された14日は上限として添えるだけ（後から出した広告 52本で9割まで届いたのは 4本）')
P('  広告セット｜倍率 14日／7日｜見せる値段 14日／7日｜クリック率 14日／7日｜1人呼ぶ値段 14日／7日（目標 1.5）｜サイト平均比｜来た100人の注文｜前の28日から｜根拠')
ST = collections.OrderedDict((h, []) for h in ('① 伸ばす（予算を寄せる先）', '② 置いておく', '③ 新しい動画を別の広告セットで', '④ 予算の基準で絞る', '⑤ 判定待ち・様子見'))
grow = {r['p'] for r in ROWS if r['m'] >= 1.5 and r['m7'] >= 1.5 and not r['young']}
for r in sorted(ROWS, key=lambda r: -r['m']):
    b = best_ctr(r['k']); n169 = r['cpm'] * 1.69 / (r['gpc'] * 10) if r['gpc'] else 99
    reach = bool(b) and b[0] * 100 >= n169
    a_ = r['act']
    if r['young'] or a_.startswith('様子見') or a_.startswith('数が少なく'):
        h = '⑤ 判定待ち・様子見'; why = '出して7日以内（新商品の基準で）' if r['young'] else ('どれもぶれの範囲' if a_.startswith('様子見') else '数が少なく比べられない')
    elif r['m'] >= 1.5:
        if r['m7'] >= 1.5: h = '① 伸ばす（予算を寄せる先）'; why = f"1人呼ぶ値段 {r['cpc']:.0f}円が目標 {r['t15']:.0f}円以下"
        else: h = '② 置いておく'; why = f"14日は 1.5 以上だが7日は {r['m7']:.2f}"
    else:
        long_drop = bool(b) and r['ctr'] / (b[0] * 100) <= 0.85
        best_txt = (f"｜いちばん押された14日 {b[0]*100:.2f}% → いま {r['ctr']:.2f}%（×{r['ctr']/(b[0]*100):.2f}・上限として）" if b else '')
        if r['rel'] >= HIGH:
            h = '③ 新しい動画を別の広告セットで'
            why = f"1人呼ぶ値段 {r['cpc']:.0f}円がサイト平均 {SITE:.0f}円の ×{r['rel']:.2f}（×{HIGH} 以上＝新しい動画で安くなりやすい側）" + ('｜' + a_.split('（', 1)[1].rstrip('）') if a_.startswith('動画') else '') + best_txt
        else:
            h = '④ 予算の基準で絞る'
            why = (a_.split('→')[0].strip() if '→' in a_ else a_) + f"｜1人呼ぶ値段はサイト平均の ×{r['rel']:.2f}（×{HIGH} 未満＝新しい動画で安くなる見込みは小さい）" + (best_txt if (a_.startswith('動画') or long_drop) else '')
            other = [o['name'] for o in ROWS if o['p'] == r['p'] and o['k'] != r['k'] and o['m'] >= 1.5]
            if other: why += f"｜同じ商品の {other[0]} へ寄せる（基準8）"
    r['h'] = h; r['why'] = why; r['b'] = b
    ST[h].append(f"  {r['name']}｜{r['m']:.2f}／{r['m7']:.2f}｜{r['cpm']:,.0f}／{r['cpm7']:,.0f}円｜{r['ctr']:.2f}／{r['ctr7']:.2f}%｜{r['cpc']:.0f}／{r['cpc7']:.0f}円（{r['t15']:.0f}円）｜×{r['rel']:.2f}｜{r['pr']:.2f}件（{r['o']}件）｜{r['move'].replace('出してから前半→後半: ', '前半→後半 ')}｜{why}")
for h, v in ST.items():
    if v:
        P(f'  {h}')
        for l in v: P(l)
P('')
P('■ 広告セットごとの案内（こうだから → こうする｜見込みは計算上の目安〔円/日〕・大きい順）（2026-12-12 ユーザー「広告セット毎に詳細にこうだからこうするべきという案内」）')
P('  見込みの式: 新しい動画＝日予算 × 倍率 ×（1 ÷ 0.87 − 1）〔サイト平均より2割以上高かった広告の次の広告は、1人呼ぶ値段が真ん中で ×0.87。27本中18本が安くなった〕。いちばん押された14日まで戻った場合は上限として添える（めったに届かない）／寄せる＝動かす額 ×（寄せる先の倍率 − この広告セットの倍率）／上げる・下げる＝動かす額 ×（倍率 − 1）〔効率が同じと置いた場合〕')
G = []
for r in ROWS:
    bud = BUD.get(r['k'][1], 0); b = r.get('b'); h = r['h']; m = r['m']; note = ''
    state = f"倍率 {m:.2f}（7日 {r['m7']:.2f}）・1人呼ぶ値段 {r['cpc']:.0f}円（倍率 1.5 の目標 {r['t15']:.0f}円・サイト平均の ×{r['rel']:.2f}）・来た100人の注文 {r['pr']:.2f}件"
    long_ = ''
    if b:
        cb = win_cpm(r['k'], b[1], b[2])
        long_ = f"いちばん押された14日（{b[1][5:]}〜{b[2][5:]}）→ いま: クリック率 {b[0]*100:.2f}% → {r['ctr']:.2f}%（×{r['ctr']/(b[0]*100):.2f}）・見せる値段 {cb:,.0f} → {r['cpm']:,.0f}円（×{r['cpm']/cb:.2f}）" if cb else ''
    if h.startswith('①'): do = f"予算を寄せる先。毎朝の一覧で条件がそろえば +2割（+{0.2*bud:,.0f}円）"; est = 0.2 * bud * (m - 1); note = '効率が同じなら'
    elif h.startswith('②'): do = 'そのまま（上げ下げは毎朝の一覧で）'; est = 0
    elif h.startswith('③'): do = '新しい動画を別の広告セット（8,000円/日・約150クリック＝約2日で判定）で。今の広告セットは触らない'; est = bud * m * (1 / 0.87 - 1); note = '1人呼ぶ値段が ×0.87 になった場合' + (f"・いちばん押された14日のクリック率まで戻った場合は {bud * m * (b[0] * 100 / r['ctr'] - 1):+,.0f}円/日（後から出した広告でそこまで届いたのは 52本中4本）" if b and b[0] * 100 > r['ctr'] else '')
    elif h.startswith('④'):
        oth = [o for o in ROWS if o['p'] == r['p'] and o['k'] != r['k'] and o['m'] >= 1.5]
        if oth: do = f"予算の2割（{0.2*bud:,.0f}円）を {oth[0]['name']} へ寄せる（基準8 の条件は毎朝の配分の計算で確かめる）"; est = 0.2 * bud * (oth[0]['m'] - m)
        else:
            do = '毎朝の一覧で下げる・止める（2日続けて 1.25 未満で −2割）'; est = -0.2 * bud * (m - 1)
            note = '赤字の分が減る' if m < 1 else '黒字のうちは下げても利益は増えない＝悪い日が続いたときの赤字を小さくする手'
    else: do = '判定日まで触らない'; est = 0
    G.append((-est, f"  {r['name']}（日予算 {bud:,}円）｜こうだから: {state}｜{long_ + '｜' if long_ else ''}前の28日から {r['move']}｜{r['why']}｜→ こうする: {do}｜見込み {est:+,.0f}円/日{'（' + note + '）' if note else ''}"))
for _, l in sorted(G): P(l)
P('  ※ 予算を上げる・下げるは、これまでどおり毎朝の一覧（7日・基準）で決める。この表は「どこに手を入れるか」を見る用（14日・広告セットごと）')
P(f'  ※ 倍率は広告セットごとの割り戻し（印の無い注文の分を商品ごとに足した）。注文 20件未満の広告セットは商品の平均の残る粗利で置いた。印が広告セットに結びつかなかった注文 {lost}件（28＋14日）')
open(OUT, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
