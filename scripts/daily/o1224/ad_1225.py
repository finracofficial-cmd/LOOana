# -*- coding: utf-8 -*-
"""12/25 定例（12/24 分）: 配信中の広告を1本ずつ（2026-12-21 ユーザー「広告商品の広告毎になにをやればいいのか、どうだからどうなのか厳密に整理して」）。
入力: data/daily/daily_ad_video.csv（Meta・広告ごと日ごと）・data/daily/daily_utm_content.csv（Shopify の印つきの注文）・o1224/ad_ranking_1218_1224_raw.json（Meta の3つの評価・7日）・o1224/prod_profit_1224.txt の7日の粗利率。
倍率（目安）＝ 印つきの売上 × その商品の7日の粗利率 ÷ その広告の広告費。印の無い注文・カタログから来た注文は入らないので、商品の倍率より低く出る。12/24 の広告費は暫定。"""
import csv, collections, json, os, re, math
D = os.path.dirname(os.path.abspath(__file__)) + '/'
END = '2026-12-24'
import datetime as _dt
D7 = [(_dt.date.fromisoformat(END) - _dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]   # 窓は END から作る（12/25 に直した。直す前は 12/17〜23 になっていた）
SITE = 103   # 直近14日のサイト平均の1人呼ぶ値段（start_1225）
# 7日の粗利率（prod_profit_1224.txt から）
GM = {}
sec7 = False
for l in open(D + 'prod_profit_1224.txt', encoding='utf-8'):
    if l.startswith('■ 7日'): sec7 = True; continue
    if sec7 and '｜' in l:
        f = l.strip().split('｜')
        try: s, c = float(f[2].replace(',', '')), float(f[3].replace(',', '')); GM[f[0]] = (s - c) / s
        except Exception: pass
GM['クリップ式ソーラーセンサーライト'] = (4980 - 1550) / 4980; GM['ホットビューラー'] = (3980 - 961) / 3980
def prod(camp):
    c = re.sub(r'\s*(v\d|V\d)$', '', camp).replace('v2', '').strip()
    return {'クリアビューレインガードフィルム': 'クリアビューレインガードフィルム', '高見えレザードアポケット': '高見えレザードアポケット',
            'スマートノーズEMS美顔器': 'スマートノーズEMS美顔器', '快適マジックインソール v4': '快適マジックインソール', '快適マジックインソール': '快適マジックインソール'}.get(c, c)
ALIAS = {'52594100228212': '52594099333012', '52575817432012': '52550574687012', '52575817434812': '52550574687012'}   # W固定スマホ車載ホルダー 主（印は別の番号で入る）
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0, 0, 0]))   # ad_id -> date -> cost, imp, clk, v3, purch
INFO, FIRST = {}, {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    a = r['ad_id']; x = A[a][r['date']]
    x[0] += float(r['cost']); x[1] += int(float(r['imp'])); x[2] += int(float(r['link_clicks'])); x[3] += int(float(r['video_3s'] or 0)); x[4] += int(float(r['purchases'] or 0))
    INFO[a] = (r['campaign'], r['adset'], r['ad'])
    if float(r['cost']) > 0: FIRST[a] = min(FIRST.get(a, r['date']), r['date'])
U = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0]))   # ad_id -> date -> orders, sales
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    a = ALIAS.get(r['utm_content'], r['utm_content'])
    if a == 'Facebook_UA' and r['utm_campaign'] == '6966272711008': a = '6966272711208'
    u = U[a][r['date']]; u[0] += int(float(r['orders'])); u[1] += float(r['gross']) - float(r['disc'])
RK = {}
raw = json.load(open(D + 'ad_ranking_1218_1224_raw.json'))
txt = raw['data']['data'] if isinstance(raw.get('data'), dict) else raw['data']
for row in csv.reader(txt.splitlines()[1:]):
    row = [c.strip() for c in row]
    if len(row) >= 7:
        sh = lambda s: s.replace('Below average (bottom 35%)', '平均以下（下位35%）').replace('Below average (bottom 20%)', '平均以下（下位20%）').replace('Below average (bottom 10%)', '平均以下（下位10%）').replace('Above average', '平均以上').replace('Average', '平均').replace('No rating', '評価なし')
        RK[row[3].strip('"')] = f"品質 {sh(row[4])}・押される {sh(row[5])}・買われる {sh(row[6])}"
def agg(a, days):
    t = [0.0, 0, 0, 0, 0]; o = [0, 0.0]
    for d in days:
        x = A[a].get(d)
        if x: t = [t[i] + x[i] for i in range(5)]
        u = U[a].get(d)
        if u: o = [o[0] + u[0], o[1] + u[1]]
    return t, o
def line(a, lab, days):
    t, o = agg(a, days)
    c, imp, clk, v3, pu = t
    if c <= 0: return f"    {lab}: 配信なし"
    p = prod(INFO[a][0]); gm = GM.get(p, 0.74)
    cpm = c / imp * 1000 if imp else 0; ctr = clk / imp * 100 if imp else 0
    cpc = c / clk if clk else float('inf'); r3 = v3 / imp * 100 if imp else 0; push = clk / v3 * 100 if v3 else 0
    ratio = o[1] * gm / c
    lo, hi = (c / (clk + 2 * math.sqrt(clk)) if clk else 0), (c / max(clk - 2 * math.sqrt(clk), 1) if clk else 0)
    per100 = o[0] / clk * 100 if clk else 0
    return (f"    {lab}: 広告費 {c:,.0f}｜見せる値段 {cpm:,.0f}円｜クリック率 {ctr:.2f}%｜1人呼ぶ値段 {cpc:,.0f}円（サイト平均の ×{cpc/SITE:.2f}・ぶれ {lo:,.0f}〜{hi:,.0f}円）"
            f"｜3秒まで見た {r3:.1f}%｜見た人が押す {push:.1f}%｜クリック {clk}｜印つきの注文 {o[0]}（来た100人 {per100:.1f}件）・売上 {o[1]:,.0f}｜倍率（目安・粗利率 {gm:.0%}）{ratio:.2f}・利益 {o[1]*gm-c:+,.0f}｜Meta の購入 {pu}")
out = ['# ' + __doc__.strip().splitlines()[0], '# 倍率（目安）は印つきの注文だけ。商品の倍率（店の表）とは違う。ぶれは 1人呼ぶ値段のクリック数からの ±2σ', '']
running = [a for a in A if A[a].get(END, [0])[0] > 0]
running.sort(key=lambda a: (INFO[a][0], INFO[a][1], INFO[a][2]))
for a in running:
    cp, ad_set, ad = INFO[a]
    out.append(f"■ {cp}｜{ad_set}｜広告{ad}（{a}・出した日 {FIRST.get(a)}）｜{RK.get(a, '評価: 7日で表示が少なく出ていない')}")
    out.append(line(a, f"12/24", [END]))
    out.append(line(a, f"7日 12/18〜23", D7))
    if FIRST.get(a, '') > '2026-12-10':
        days = sorted(d for d in A[a] if FIRST[a] <= d <= END)
        out.append(line(a, f"出してから {FIRST[a][5:]}〜", days))
    out.append('')
open(D + 'ad_1225.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
