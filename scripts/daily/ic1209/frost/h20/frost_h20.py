# 12/09 21:0x ユーザー「新しく出したあの商品ダメかな？」＝車用フロントガラス凍結防止カバー（11:45 出稿・12:53 最初の配信）。日中の数字＝予算・停止の提案はしない
import json, math, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
m = json.load(open(D + 'meta_hourly_frost_1209_2102_raw.json'))['data']['data'].split('\n')[1:]
rows = [r.strip().split(',') for r in m]
z = lambda x: 0 if x in ('null', '') else float(x)
c = sum(z(r[3]) for r in rows); im = sum(z(r[4]) for r in rows); ck = sum(z(r[5]) for r in rows); lpv = sum(z(r[6]) for r in rows); atc = sum(z(r[7]) for r in rows); pu = sum(z(r[8]) for r in rows)
S = json.load(open(D + 'shop_today_1209_2102_raw.json'))['data']
lp = [r for r in S['lp']['tableData']['rows'] if r['landing_page_path'].startswith('/products/magnetic-anti-frost')][0]
od = sum(int(r['orders']) for r in S['p']['tableData']['rows'] if r['product_title'] and '凍結防止カバー' in r['product_title'])
price, cost = 4980, 1499; gp = price - cost; cpc = c / ck
L = []; P = L.append
P(f'Meta 12〜20時台: 広告費 {c:,.0f}・表示 {im:,.0f}・{ck:.0f}クリック（クリック率 {ck/im:.2%}・1人呼ぶ値段 {cpc:.0f}円・CPM {c/im*1000:,.0f}）・LPV {lpv:.0f}・カート {atc:.0f}・購入 {pu:.0f}')
P('  時間別のクリック率: ' + '・'.join(f"{r[1][1:3]}時 {z(r[5])/z(r[4]):.1%}" for r in rows if z(r[4]) > 10))
P(f"Shopify 今日: 商品ページから入った来訪 {lp['sessions']}・カート {lp['sessions_with_cart_additions']}・決済画面 {lp['sessions_that_reached_checkout']}・購入 {lp['sessions_that_completed_checkout']}／この商品の注文 {od}")
P(f'事故停止の線 {gp*3:,}円 → いま {c/(gp*3):.0%}')
for name, k in (('1.25', 1.25), ('1.5', 1.5), ('1.94（当たりの下の端）', 1.94)):
    per = gp / k / cpc; lam = ck / per
    P(f'  倍率 {name} の買われ方（{per:.1f}人に1個）なら {ck:.0f}クリックの見込み {lam:.2f}個 → 0個は {math.exp(-lam):.0%}')
for name, r in (('店のふだん（7日 6.5% 前後）', 0.065), ('2WAY防眩サンバイザーの初日（4/45）', 4 / 45)):
    lam = int(lp['sessions']) * r; P(f"  カート率 {name} なら {lp['sessions']}来訪で見込み {lam:.1f} → 0 は {math.exp(-lam):.0%}")
P('公開ページ 21:0x（iPhone 13・計測の通信は止めた）: 4,980円・「カートに追加する」は押せてカートに入った＝壊れていない')
open(D + 'frost_h20.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
