# -*- coding: utf-8 -*-
"""ChatGPT に渡す資料（CSV）を作る。2026-12-18 ユーザー「CHATGPTにも分析かけたい。そのために渡す情報も整理して」
使い方: python3 scripts/chatgpt/export_pack.py <開始日> <終了日> <店全体の日別の取得 raw.json> <出力フォルダ>
数字は data/daily と budget-snapshots.csv から作る（店全体の来訪・注文だけ Shopify の取得を使う）。
個人の情報（お客さんの名前・メール・操作した人の名前）は入れない。"""
import csv, sys, json, collections, datetime, os
R = '/home/user/LOOana/'
START, END, STORE_RAW, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(OUT, exist_ok=True)
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
def days(a, b):
    a, b = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    return [(a + datetime.timedelta(k)).isoformat() for k in range((b - a).days + 1)]
D = days(START, END)
def w(name, header, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8-sig', newline='') as f:
        x = csv.writer(f); x.writerow(header); x.writerows(rows)
# ---- 03 商品別・日別 ----
names = sorted(set(g['S'].keys()) | set(g['A'].keys()) - {'カタログ全部（テスト）'})
SS = {n: {r['date']: r for r in g['series'](n)} for n in names}
prod_rows = []; cogs_day = collections.defaultdict(float); unk = collections.defaultdict(list)
for n in names:
    for d in D:
        r = SS[n].get(d)
        if not r: continue
        if not (r['sales'] or (r['ad'] or 0) > 0.5): continue
        if r['cost'] is None and r['sales']: unk[d].append(n)
        cogs_day[d] += r['cost'] or 0
        gp = r['sales'] - (r['cost'] or 0)
        prod_rows.append([d, n, r['qty'] if r['qty'] is not None else '', r['sales'], r['cost'] if r['cost'] is not None else '', round(r['ad'] or 0), round(r['profit']),
                          round(gp / r['ad'], 2) if (r['ad'] or 0) > 0.5 else ''])
w('03_商品別_日別.csv', ['日付', '商品', '個数', '売上_値引後', '原価', '広告費', '利益', '倍率_粗利÷広告費'], prod_rows)
# ---- 02 店全体・日別 ----
st = json.load(open(STORE_RAW))['data']
SES = {r['day']: r for r in st['s']['tableData']['rows']}; ORD = {r['day']: r for r in st['o']['tableData']['rows']}
AD = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv', encoding='utf-8')): AD[r['date']] += float(r['cost'])
store_rows = []
for d in D:
    s, o = SES[d], ORD[d]
    sales = int(o['gross_sales']) + int(o['discounts'])
    pr = sales - cogs_day[d] - AD[d]
    store_rows.append([d, '月火水木金土日'[datetime.date.fromisoformat(d).weekday()], s['sessions'], s['sessions_with_cart_additions'], s['sessions_that_reached_checkout'], s['sessions_that_completed_checkout'],
                       o['orders'], o['gross_sales'], -int(o['discounts']), -int(o['returns']), sales, round(cogs_day[d]), round(AD[d]), round(pr), round((sales - cogs_day[d]) / AD[d], 2)])
w('02_店全体_日別.csv', ['日付', '曜日', '来訪', 'カートに入れた来訪', '決済画面まで来た来訪', '購入した来訪', '注文', '売上_値引前', '値引', '返品', '売上_値引後', '原価', '広告費', '利益', '倍率_粗利÷広告費'], store_rows)
# ---- 04 広告別・日別（Meta）＋ 印つきの注文 ----
ALIAS = {'52575817432012': '52575817432012', '52575817434812': '52575817434812'}
U = collections.defaultdict(lambda: [0, 0, 0])
utm_rows = []
for r in csv.DictReader(open(R + 'data/daily/daily_utm_content.csv', encoding='utf-8')):
    if START <= r['date'] <= END:
        sale = int(r['gross']) - int(r['disc'])
        U[(r['date'], r['utm_content'])][0] += int(r['orders']); U[(r['date'], r['utm_content'])][1] += sale; U[(r['date'], r['utm_content'])][2] += int(r['items'])
        utm_rows.append([r['date'], r['utm_campaign'], r['utm_content'], r['orders'], sale, r['items']])
ad_rows = []
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if not (START <= r['date'] <= END): continue
    u = U.get((r['date'], r['ad_id']), [0, 0, 0])
    ad_rows.append([r['date'], r['campaign'], r['adset'], r['ad'], r['ad_id'], round(float(r['cost'])), r['imp'], r['link_clicks'], r['video_3s'], r['purchases'], u[0], u[1], u[2]])
w('04_広告別_日別.csv', ['日付', 'キャンペーン', '広告セット', '広告', '広告ID', '広告費', '表示', 'リンククリック', '3秒まで見た', 'Meta計上の購入', '印つき注文_Shopify', '印つき売上_値引後', '印つき個数'], ad_rows)
w('05_印つき注文_日別.csv', ['日付', 'utm_campaign（MetaのキャンペーンID）', 'utm_content（Metaの広告ID）', '注文', '売上_値引後', '個数'], utm_rows)
# ---- 06 いまの日予算 ----
SNAPDAY = (datetime.date.fromisoformat(END) + datetime.timedelta(1)).isoformat()   # 終了日の翌朝の日予算（a・b など同じ日の記録は上書きで最後を使う）
snap = collections.OrderedDict()
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    if r['snapshot_date'][:10] == SNAPDAY: snap[(r['campaign'], r['adset'])] = int(r['daily_budget'])
w('06_いまの日予算.csv', ['キャンペーン', '広告セット', '日予算'], [[c, a, b] for (c, a), b in snap.items() if b > 0])
print('商品行', len(prod_rows), '店', len(store_rows), '広告', len(ad_rows), '印', len(utm_rows), '予算', sum(1 for b in snap.values() if b > 0), sum(snap.values()))
print('原価が出せない日（売価が窓内で変わった商品）', {d: v for d, v in unk.items()})
