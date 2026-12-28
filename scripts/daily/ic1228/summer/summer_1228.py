# -*- coding: utf-8 -*-
"""12/28 ユーザー「lootyを深く分析してよ。また夏とかになれば復活しそう？」
保存済みのデータだけ（season_1214 の読み込み部分をそのまま使う・新しい取得なし）:
 ① 夏物の主な商品の月ごと（売上・個数・広告費・倍率・利益・1人呼ぶ値段・来た1人の粗利・クリック率）
 ② 店全体の月ごとの 見せる値段・クリック率・1人呼ぶ値段（4月〜・daily_ad_video）
 ③ 夏物の週ごと（6/29〜10/4・data/daily）＝いつ・どう終わったか
"""
import os, collections, csv, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'ic1214', 'season', 'season_1214.py')
code = open(SRC, encoding='utf-8').read()
code = code[:code.index('out = []')]
g = {'__file__': SRC}
exec(code, g)
SALES, AD, COST, KIND, cname, ROOT = g['SALES'], g['AD'], g['COST'], g['KIND'], g['cname'], g['ROOT']

# Meta 広告×日（4/1〜）: 商品×月の 表示・クリック
IMP = collections.defaultdict(float); CL = collections.defaultdict(float); ADV = collections.defaultdict(float)
ST = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'daily', 'daily_ad_video.csv'), encoding='utf-8')):
    m = r['date'][:7]; x = cname(r['campaign'])
    c, i, k = float(r['cost']), float(r['imp'] or 0), float(r['link_clicks'] or 0)
    IMP[(m, x)] += i; CL[(m, x)] += k; ADV[(m, x)] += c
    s = ST[m]; s[0] += c; s[1] += i; s[2] += k

out = []
def P(s=''):
    out.append(s); print(s)
P('LOOTY 夏は戻るか（保存済みのデータ・新しい取得なし）')
P('倍率＝粗利÷広告費。原価は今の値段（目安）。1人呼ぶ値段＝広告費÷リンクのクリック（4月〜）。来た1人の粗利＝粗利÷クリック。')
P()
P('■ 店全体の月ごと（Meta・4月〜）  見せる値段/1,000回｜クリック率｜1人呼ぶ値段')
for m in sorted(ST):
    if m < '2026-04': continue
    c, i, k = ST[m]
    P(f"  {m}  {c / i * 1000:6,.0f}円｜{k / i:6.2%}｜{c / k:5.0f}円")
P()
SUM = ['形状記憶日傘', '完全遮光・形状記憶', '害虫ブロッカー', '4WAY', '接触冷感UVパーカー', '偏光・調光サングラス', '卓上冷感クーラー', '5WAY腰掛けファン', '瞬間冷感ポンチョ']
MONTHS = ['2026-03', '2026-04', '2026-05', '2026-06', '2026-07', '2026-08', '2026-09', '2026-10']
P('■ 夏物の主な商品の月ごと  個数｜広告費｜倍率｜利益｜1人呼ぶ値段｜来た1人の粗利｜クリック率')
tot = collections.defaultdict(lambda: [0.0, 0, 0.0, 0.0, 0.0, 0.0])
for x in SUM:
    P(f"  {x}（原価 {COST.get(x, 0):,.0f}円）")
    for m in MONTHS:
        s, q, o = SALES.get((m, x), [0, 0, 0]); a = AD.get((m, x), 0.0)
        if q == 0 and a < 1000: continue
        gp = s - COST.get(x, 0) * q
        k, i = CL.get((m, x), 0), IMP.get((m, x), 0)
        t = tot[m]; t[0] += s; t[1] += q; t[2] += a; t[3] += gp; t[4] += k; t[5] += i
        cpc = f"{a / k:4.0f}円" if k else '  —  '; gpc = f"{gp / k:4.0f}円" if k else '  —  '; ctr = f"{k / i:5.2%}" if i else '  —  '
        P(f"    {m}  {q:5d}個｜{a:10,.0f}｜{gp / a if a else 0:5.2f}｜{gp - a:+11,.0f}｜{cpc}｜{gpc}｜{ctr}")
P('  夏物9本の合計')
for m in MONTHS:
    s, q, a, gp, k, i = tot[m]
    if q == 0: continue
    P(f"    {m}  {q:5d}個｜{a:10,.0f}｜{gp / a if a else 0:5.2f}｜{gp - a:+11,.0f}｜{(a / k if k else 0):4.0f}円｜{(gp / k if k else 0):4.0f}円｜{(k / i if i else 0):5.2%}")
P()

# ③ 週ごと（data/daily・6/29〜）
SN = {'形状記憶日傘', '完全遮光・形状記憶・晴雨兼用・UV日傘', '害虫ブロッカー', '4WAY 取り付けOK 小型瞬間冷却ハンディファン', '接触冷感UVパーカー',
      '偏光・調光サングラス', '卓上冷感クーラー', '5WAY腰掛けファン', '瞬間冷感ポンチョ'}
import re
def nm2(t): return re.sub(r'【[^】]*】', '', t or '').replace('LOOTY', '', 1).strip()
SW = collections.defaultdict(lambda: [0.0, 0.0]); AW = collections.defaultdict(float); QW = collections.defaultdict(float)
d0 = datetime.date(2026, 6, 29)
wk = lambda d: (datetime.date.fromisoformat(d) - d0).days // 7
ALL = collections.defaultdict(float)
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'daily', 'daily_sales.csv'), encoding='utf-8')):
    if r['date'] > '2026-10-04': continue
    n = nm2(r['name']); net = float(r['gross']) + float(r['disc'])
    ALL[wk(r['date'])] += net
    if n in SN:
        x = g['pname'](r['name'])
        price = None
        SW[wk(r['date'])][0] += net
        SW[wk(r['date'])][1] += float(r['gross']) / 1.0 * 0  # 個数は使わない
        QW[wk(r['date'])] += net - 0
        AW[('gp', wk(r['date']))] += net - COST.get(x, 0) * 0
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'daily', 'daily_ad.csv'), encoding='utf-8')):
    if r['date'] > '2026-10-04' or r['date'] < '2026-06-29': continue
    x = cname(r['campaign'])
    if x in SUM: AW[wk(r['date'])] += float(r['cost'])
P('■ 夏物9本の週ごと（6/29〜・売上は値引後・倍率の代わりに売上÷広告費）  売上/日｜広告費/日｜売上÷広告費｜店の売上に占める割合')
for w in sorted(k for k in SW if isinstance(k, int)):
    s = SW[w][0]; a = AW.get(w, 0.0); day = d0 + datetime.timedelta(days=7 * w)
    P(f"  {day:%m/%d}〜  {s / 7:10,.0f}｜{a / 7:9,.0f}｜{(s / a if a else 0):5.2f}｜{s / ALL[w]:5.1%}")
open(os.path.join(HERE, 'summer_1228.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
