# -*- coding: utf-8 -*-
"""12/23 定例: 「配分」のブロックに並べる、広告セットごとの利益（7日・14日・7週／冬テストは出してからの通算）。
利益 = その広告セットの印つき（utm_content）の注文の売上（値引後・一緒に買われたほかの商品も含む）− その原価 − その広告セットの広告費。
入力: o1222/adset_profit_1102_1222_raw.json（Shopify・日×utm_content×商品×バリエーション）・data/daily/daily_ad_video.csv（広告費・クリック）・
      data/daily/daily_utm_content.csv（注文数）・/tmp/rep1222w.pkl（原価・売価）。数字はファイルから読む。"""
import json, re, csv, collections, datetime, pickle, math, os
os.chdir('/home/user/LOOana')
RAW = json.load(open('scripts/daily/o1222/adset_profit_1102_1222_raw.json'))['data']
for k, v in RAW.items(): assert not v['parseErrors'] and len(v['tableData']['rows']) < 1000, k
pk = pickle.load(open('/tmp/rep1222w.pkl', 'rb')); COST = pk['COST']; PRICE = pk['PRICE']
def short(t): return re.sub(r'【[^】]*】', '', t or '').replace('LOOTY', '').strip()
def ccost(n, v):
    if n == 'ナノガラス脱毛パッド': return 757 if v in ('セージグリーン', 'ピュアホワイト') else 740
    if n == 'むくみ取りかっさ': return {'シルバー': 1149, 'アメジスト': 1186, 'ピンク': 858}[v]
    if n == '壁掛けディスペンサー': return 2604 if '3本' in v else 2114
    if n == 'クリア仕上げガラスクロス': return {'ブラック / 20x30cm': 717, 'ブラック / 30x30cm': 757, 'グレー / 30x30cm': 757, 'グレー / 20x30cm': 836}[v]
    if n == '高見えレザーヘッドレストフック': return 732
    if n == 'すき間収納シートポケット': return 956 if '2' in v else 760
    assert n in COST, (n, v)
    return COST[n]
END = datetime.date(2026, 12, 22)
def days(n): return [(END - datetime.timedelta(i)).isoformat() for i in range(n)]
since = lambda d0: [(END - datetime.timedelta(i)).isoformat() for i in range((END - datetime.date.fromisoformat(d0)).days + 1)]
PAIRS = [
    ('W固定スマホ車載ホルダー', '52550574686812', ['wfix_adset'], 'W固定スマホ車載ホルダー',
     {'主': ('W固定スマホ車載ホルダー', ('52575817432012', '52575817434812', '52550574687012')), '-sab': ('W固定スマホ車載ホルダー -sab', ('52576417698612',))},
     [('12/22（昨日）', days(1)), ('7日（12/16〜12/22）', days(7)), ('14日（12/09〜12/22）', days(14)), ('7週（11/02〜12/22）', since('2026-11-02'))]),
    ('伸縮ガラスクリーナー', '52565416390612', ['glass_adset_a', 'glass_adset_b'], '伸縮ガラスクリーナー',
     {'主': ('伸縮ガラスクリーナー', ('52565416390412', '52590122221812', '52585522589612', '52585522590812', '52585513475212')), 'sabu': ('伸縮ガラスクリーナー sabu', ('52574893796212',))},
     [('12/22（昨日）', days(1)), ('7日（12/16〜12/22）', days(7)), ('14日（12/09〜12/22）', days(14)), ('7週（11/02〜12/22）', since('2026-11-02'))]),
    ('ナノガラス脱毛パッド', '6982162094208', ['nano_adset'], 'ナノガラス脱毛パッド',
     {'今の広告セット': ('ナノガラス脱毛パッド２', ('6982375685008',)), '冬テスト': ('ナノガラス脱毛パッド２冬テスト', ('52591064841012',))},
     [('12/22（昨日）', days(1)), ('7日（12/16〜12/22）', days(7)), ('出してからの通算（12/06〜12/22）', since('2026-12-06'))]),
]
VID = list(csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8'))); UT = list(csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')))
out = []
def P(s=''): print(s); out.append(s)
P('# 広告セットごとの利益（印つきの注文・一緒に買われたほかの商品も含む）。利益 = 売上（値引後）− 原価 − その広告セットの広告費。12/22 の広告費は暫定')
for prod, camp_id, keys, camp_name, sets, wins in PAIRS:
    lab_of = {i: l for l, (_, ids) in sets.items() for i in ids}
    SL = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))
    other = collections.Counter()
    for key in keys:
        for r in RAW[key]['tableData']['rows']:
            n = short(r['product_title']); c = r['order_utm_content']
            if not n: continue
            if c not in lab_of: other[c] += float(r['gross_sales']) + float(r['discounts']); continue
            g = float(r['gross_sales']); dc = float(r['discounts']); q = int(r['net_items_sold']); x = SL[lab_of[c]][r['day'][:10]]
            x[0] += g + dc
            if n.startswith('VIP特典') or n == '優先配送': continue
            pr = PRICE.get(n); units = round(g / pr) if pr and abs(g / pr - round(g / pr)) < 1e-6 else q
            x[1] += units * ccost(n, r['product_variant_title'])
    AD = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0]))
    name2lab = {nm: l for l, (nm, _) in sets.items()}
    for r in VID:
        if r['campaign'] == camp_name and r['adset'] in name2lab:
            x = AD[name2lab[r['adset']]][r['date']]; x[0] += float(r['cost']); x[1] += int(r['link_clicks'] or 0); x[2] += int(r['imp'] or 0)
    OR = collections.defaultdict(lambda: collections.defaultdict(int))
    for r in UT:
        if r['utm_campaign'] == camp_id and r['utm_content'] in lab_of: OR[lab_of[r['utm_content']]][r['date']] += int(r['orders'])
    P(f'■ {prod}（{"｜".join(sets)}）')
    for tag, ds in wins:
        row = []; res = {}
        for lab in sets:
            c = sum(AD[lab][d][0] for d in ds if d in AD[lab]); k = sum(AD[lab][d][1] for d in ds if d in AD[lab])
            s = sum(SL[lab][d][0] for d in ds if d in SL[lab]); cs = sum(SL[lab][d][1] for d in ds if d in SL[lab]); o = sum(OR[lab][d] for d in ds if d in OR[lab])
            res[lab] = (c, k, s, cs, o)
            row.append(f"{lab} 利益 {s-cs-c:+,.0f}（{o}注文・倍率 {(s-cs)/c if c else 0:.2f}・広告費 {c:,.0f}・1人 {c/k if k else 0:.0f}円・来た100人 {o/k*100 if k else 0:.2f}件）")
        (la, a), (lb, b) = list(res.items()); tail = ''
        if a[4] and b[4] and a[0] and b[0] and a[2] > a[3] and b[2] > b[3]:
            rat = ((b[2] - b[3]) / b[0]) / ((a[2] - a[3]) / a[0]); se = math.sqrt(1 / a[4] + 1 / b[4]); tail = f"｜倍率の比（{lb} ÷ {la}）×{rat:.2f}（幅 ×{rat*math.exp(-2*se):.2f}〜×{rat*math.exp(2*se):.2f}）"
        P(f"  {tag}: " + '｜'.join(row) + tail)
    if other: P('  （どちらの広告セットでもない印の売上: ' + '・'.join(f"{k or '空'} {v:,.0f}" for k, v in other.most_common(5)) + '）')
    P('')
open('scripts/daily/o1222/adset_profit_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
