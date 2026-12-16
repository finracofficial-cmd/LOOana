# -*- coding: utf-8 -*-
"""12/17 00時台 ユーザー「スマホホルダーの広告セット毎の利益は？それもみないと判断できない」
W固定スマホ車載ホルダーの広告セット（主・-sab）ごとの利益。
利益 = その広告セットの印つき（utm_content）の注文の売上（値引後・一緒に買われたほかの商品も含む）− その原価 − その広告セットの広告費。
入力: shop_wfix_adset_1102_1216_raw.json（Shopify・日×utm_content×商品／W固定の商品の日×utm）・data/daily/daily_ad_video.csv（広告費・クリック）・
      data/daily/daily_utm_content.csv（注文数）・/tmp/rep1216w.pkl（原価・売価）"""
import json, re, csv, collections, datetime, pickle, math, os
os.chdir('/home/user/LOOana')
RAW = json.load(open('scripts/daily/ic1217/wfix/shop_wfix_adset_1102_1216_raw.json'))['data']
assert not RAW['adset']['parseErrors'] and not RAW['src']['parseErrors']
rowsA = RAW['adset']['tableData']['rows']; rowsS = RAW['src']['tableData']['rows']
assert len(rowsA) < 1000 and len(rowsS) < 1000, (len(rowsA), len(rowsS))
pk = pickle.load(open('/tmp/rep1216w.pkl', 'rb')); COST = pk['COST']; PRICE = pk['PRICE']
def short(t):
    if not t: return ''
    t = re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
    return t
SETS = {'主': ('52575817432012', '52575817434812', '52550574687012'), '-sab': ('52576417698612',)}
ADSET = {'主': 'W固定スマホ車載ホルダー', '-sab': 'W固定スマホ車載ホルダー -sab'}
lab_of = {i: l for l, ids in SETS.items() for i in ids}
# 売上・原価（日×広告セット）
SL = collections.defaultdict(lambda: collections.defaultdict(lambda: dict(s=0.0, k=0.0, wq=0, osales=0.0, other=collections.Counter())))
unknown = collections.Counter(); others = set()
for r in rowsA:
    n = short(r['product_title']); c = r['order_utm_content']
    if not n or c not in lab_of:
        if n and c not in lab_of: unknown[c] += float(r['gross_sales'])
        continue
    g = float(r['gross_sales']); dc = float(r['discounts']); q = int(r['net_items_sold']); x = SL[lab_of[c]][r['day'][:10]]
    if n.startswith('VIP特典') or n == '優先配送': x['s'] += g + dc; continue
    if n == 'ナノガラス脱毛パッド':   # 色で原価が違う（白・緑 757／黒・ピンク 740）
        cst = 757 if r['product_variant_title'] in ('セージグリーン', 'ピュアホワイト') else 740
    else:
        assert n in COST, n
        cst = COST[n]
    units = round(g / PRICE[n]) if n in PRICE and PRICE[n] and abs(g / PRICE[n] - round(g / PRICE[n])) < 1e-6 else q
    x['s'] += g + dc; x['k'] += units * cst
    if n == 'W固定スマホ車載ホルダー': x['wq'] += units
    else: x['osales'] += g + dc; x['other'][n] += units; others.add(n)
# 広告費・クリック（日×広告セット）
AD = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0]))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['campaign'] == 'W固定スマホ車載ホルダー' and r['date'] >= '2026-11-02':
        lab = '-sab' if r['adset'].endswith('-sab') else '主'; assert r['adset'] == ADSET[lab], r['adset']
        x = AD[lab][r['date']]; x[0] += float(r['cost']); x[1] += int(r['link_clicks'] or 0); x[2] += int(r['imp'] or 0)
# 注文数（日×広告セット）
OR = collections.defaultdict(lambda: collections.defaultdict(int))
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['utm_campaign'] == '52550574686812' and r['utm_content'] in lab_of: OR[lab_of[r['utm_content']]][r['date']] += int(r['orders'])
END = datetime.date(2026, 12, 16)
def days(n): return [(END - datetime.timedelta(i)).isoformat() for i in range(n)]
WINS = [('12/16（昨日）', days(1)), ('3日（12/14〜12/16）', days(3)), ('7日（12/10〜12/16）', days(7)), ('14日（12/03〜12/16）', days(14)), ('7週（11/02〜12/16）', days(45))]
out = []
def P(s=''): print(s); out.append(s)
P('# W固定スマホ車載ホルダー: 広告セットごとの利益（印つきの注文・一緒に買われたほかの商品も含む）')
P('# 利益 = 売上（値引後）− 原価 − その広告セットの広告費。W固定スマホ車載ホルダーは 売価 3,980・原価 %d' % COST['W固定スマホ車載ホルダー'])
if unknown: P('# 主・-sab のどちらでもない utm_content: ' + str(dict(unknown)))
RES = {}
for tag, ds in WINS:
    P(f'■ {tag}')
    for lab in ('主', '-sab'):
        c = sum(AD[lab][d][0] for d in ds); k = sum(AD[lab][d][1] for d in ds); im = sum(AD[lab][d][2] for d in ds)
        s = sum(SL[lab][d]['s'] for d in ds if d in SL[lab]); cs = sum(SL[lab][d]['k'] for d in ds if d in SL[lab])
        wq = sum(SL[lab][d]['wq'] for d in ds if d in SL[lab]); os_ = sum(SL[lab][d]['osales'] for d in ds if d in SL[lab])
        o = sum(OR[lab][d] for d in ds); p = s - cs - c; m = (s - cs) / c if c else 0
        se = 1 / math.sqrt(o) if o else 0
        RES[(tag, lab)] = dict(c=c, k=k, s=s, cs=cs, o=o, p=p, m=m, wq=wq)
        P(f"  {lab}: 広告費 {c:,.0f}（{c/len(ds):,.0f}円/日）・クリック {k}・1人 {c/k if k else 0:.0f}円・見せる値段 {c/im*1000 if im else 0:,.0f}円・クリック率 {k/im*100 if im else 0:.2f}%｜注文 {o}（来た100人に {o/k*100 if k else 0:.2f}件）・W固定 {wq}個・ほかの商品の売上 {os_:,.0f}｜売上 {s:,.0f}・原価 {cs:,.0f}｜利益 {p:+,.0f}（{p/len(ds):+,.0f}円/日）・倍率 {m:.2f}" + (f"（注文数のぶれ ±{2*se*100:.0f}%）" if o else ''))
    a, b = RES[(tag, '主')], RES[(tag, '-sab')]
    if a['o'] and b['o'] and a['m'] > 0 and b['m'] > 0:
        gp_a = (a['s'] - a['cs']) / a['c']; gp_b = (b['s'] - b['cs']) / b['c']; rat = gp_b / gp_a; se = math.sqrt(1 / a['o'] + 1 / b['o'])
        P(f"  → 倍率の比（-sab ÷ 主）×{rat:.2f}（注文数から見た幅 ×{rat*math.exp(-2*se):.2f}〜×{rat*math.exp(2*se):.2f}）")
    P('')
if others: P('一緒に買われたほかの商品: ' + '・'.join(sorted(others)))
# 予算を寄せたときの見込み（計算上の目安）: 動かす額 ×（寄せる先の倍率 − 自分の倍率）
P('')
P('■ 主 4,000 → 3,200・-sab 8,000 → 8,800 に寄せたときの利益の変化（動かす 800円 ×（-sab の倍率 − 主の倍率）・計算上の目安）')
for tag, _ in WINS[2:]:
    a, b = RES[(tag, '主')], RES[(tag, '-sab')]; P(f"  {tag} の倍率で: {800 * (b['m'] - a['m']):+,.0f}円/日（主 {a['m']:.2f}・-sab {b['m']:.2f}）")
# W固定の商品がどこから売れたか
P('')
P('■ W固定スマホ車載ホルダーの商品が、どの広告の印で売れたか（売上・値引後｜個数）')
for tag, ds in WINS[:4]:
    src = collections.defaultdict(lambda: [0.0, 0])
    for r in rowsS:
        if r['day'][:10] not in ds or not r.get('order_utm_campaign') and float(r['gross_sales']) == 0 and r.get('order_utm_campaign') is not None: pass
        if r['day'][:10] not in ds: continue
        g = float(r['gross_sales']); dc = float(r['discounts'])
        if g == 0: continue
        camp = r['order_utm_campaign']; cont = r['order_utm_content']
        key = ('主の広告' if cont in SETS['主'] else '-sab の広告') if camp == '52550574686812' and cont in lab_of else ('カタログ全部（テスト）' if camp == '6966272711008' else ('印なし' if not camp else 'ほかの広告'))
        src[key][0] += g + dc; src[key][1] += round(g / 3980)
    P(f"  {tag}: " + '｜'.join(f"{k} {v[0]:,.0f}円・{v[1]}個" for k, v in sorted(src.items(), key=lambda kv: -kv[1][0])) + f"｜合計 {sum(v[1] for v in src.values())}個")
open('scripts/daily/ic1217/wfix/wfix_adset_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
