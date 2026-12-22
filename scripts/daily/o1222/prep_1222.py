# -*- coding: utf-8 -*-
"""12/23 定例: Meta・Shopify の取得結果（*_raw.json・会話の記録からそのまま保存）を、毎日のスクリプトが読む形のテキストにする。
Meta は data_query（fresh・1日ずつ）で取得: 12/21＝確定（12/23 00時台の取り直し）・12/22＝暫定（12/23 00時台）"""
import json, os, re, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; P = D + '../o1221/'
def table(f):
    t = json.load(open(D + f))['data']['data']; rows = []
    for l in t.split('\n')[1:]:
        l = l.strip()
        if not l: continue
        if l.startswith('"'): h, rest = l[1:].split('",', 1); rows.append([h] + rest.split(','))
        else: rows.append(l.split(','))
    return rows
z = lambda x: 0 if x in ('null', '') else int(round(float(x)))
ads = {d: [(r[1], r[2], r[3], z(r[4]), z(r[5]), z(r[6]), z(r[7]), z(r[8]), z(r[9])) for r in table(f) if r[0] == d and z(r[4])] for d, f in (('2026-12-21', 'meta_ad_1221_raw.json'), ('2026-12-22', 'meta_ad_1222_raw.json'))}
# キャンペーン別
out = ['# data_query FA fresh・12/23 00時台の取得（1日ずつ・広告別を足したもの）・12/21（確定）と12/22（暫定）のキャンペーン別 date,campaign,cost,imp,link_clicks,LPV,ATC,purchase（null→0・広告費0の行は除いた）']
camp = {}
for d in ads:
    c = collections.OrderedDict()
    for r in ads[d]:
        x = c.setdefault(r[0], [0] * 6)
        for i in range(6): x[i] += r[3 + i]
    camp[d] = c
    for k in sorted(c): out.append(','.join([d, k] + [str(v) for v in c[k]]))
open(D + 'meta_camp_1221_1222_raw.txt', 'w').write('\n'.join(out) + '\n')
# 広告別（購入つき）
out = ['# data_query FA fresh・12/23 00時台の取得（1日ずつ）。広告費0の行は除いた。date,campaign,adset,ad,cost,imp,link_clicks,purchase（Meta 計上・null→0）。12/21 は確定・12/22 は暫定']
for d in ads:
    for r in ads[d]: out.append(','.join([d, r[0], r[1], r[2], str(r[3]), str(r[4]), str(r[5]), str(r[8])]))
open(D + 'ad_purchase_1221_1222.txt', 'w').write('\n'.join(out) + '\n')
# 広告別の積み上げ（10/26〜）: 12/21 を確定値に置き換え、12/22 を足す
old = [l.rstrip('\n') for l in open(P + 'ad_level_1026_1221.txt') if l[0] != '#' and not l.startswith('2026-12-21,')]
out = ['# data_query FA・o1221/ad_level_1026_1221.txt の 12/21 を確定値（12/23 00時台の取り直し）に置き換え、12/22（暫定）を足したもの。date,campaign,adset,ad,cost,imp,link_clicks（購入は o1222/ad_purchase_1221_1222.txt）'] + old
for d in ads:
    for r in ads[d]: out.append(','.join([d, r[0], r[1], r[2], str(r[3]), str(r[4]), str(r[5])]))
open(D + 'ad_level_1026_1222.txt', 'w').write('\n'.join(out) + '\n')
# アカウントの日別（10/4〜）: date,cost,imp,reach(0),link_clicks,LPV,ATC,purchase
old = [l.rstrip('\n') for l in open(P + 'meta_acct_daily_1004_1221.txt') if l[0] != '#' and not l.startswith('2026-12-21,')]
out = ['# o1221/meta_acct_daily_1004_1221.txt の 12/21 を確定値に置き換え、12/22（暫定）を足したもの。o1222/meta_camp_1221_1222_raw.txt の合計（reach は足せないので 0）'] + old
for d in ads:
    t = [sum(c[i] for c in camp[d].values()) for i in range(6)]; out.append(','.join([d, str(t[0]), str(t[1]), '0'] + [str(x) for x in t[2:]]))
open(D + 'meta_acct_daily_1004_1222.txt', 'w').write('\n'.join(out) + '\n')
# 予算（data_query・取り込みが数時間遅れることがある）
out = ['# data_query FA fresh・12/23 00時台取得（12/22 の広告セット別・日予算は取得時点の値）campaign,adset,status,daily_budget,cost（12/22・暫定）',
       '# 12/22 の Meta の変更（変更履歴と直読・JST）: 06:03〜06:09 の予算と停止（2026-12-22a＝合計 143,500・伸縮ガラスクリーナー sabu 3 と快適マジックインソール v4-2 広告B を停止）・15:54〜16:01 広告の追加3本（インソール D・ドアポケット C・スピン B）と高見えレザードアポケット v2 広告A の停止（予算は変えていない）',
       '# 同じ時刻に campaign_and_resource_get（status ENABLED）で直読: 配信中は ' + str(len(json.load(open(D + 'campaigns_enabled_1223_raw.json'))['data']['data']['results'])) + 'キャンペーン']
for r in table('budgets_1223_raw.json'): out.append(','.join([r[0], r[1], r[2], str(z(r[3])), str(z(r[4]))]))
open(D + 'budgets_1223.txt', 'w').write('\n'.join(out) + '\n')
# 時間別
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
out = ['# Shopify・Meta とも 12/23 00時台の取得。12/22 の時間別', '# V＝Shopify FROM sales SHOW orders, gross_sales, discounts GROUP BY hour_of_day: hour,orders,gross,disc（行のない時間は注文0）',
       '# T＝Shopify FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY hour_of_day: hour,sessions,cart,checkout,done',
       '# MH＝Meta data_query アカウント・時間別（fresh）: hour,cost,imp,LPV,ATC,purchase,link_click']
for h, o, g, dc in json.load(open(D + 'hourly_sales_1222_raw.json'))['rows']: out.append(f'V,{h},{o},{g},{-int(dc)}')
for r in json.load(open(D + 'hourly_sess_1222_raw.json'))['rows']: out.append('T,' + ','.join(r))
for r in table('meta_hourly_1222_raw.json'): out.append(f'MH,{int(r[0][:2])},{z(r[1])},{z(r[2])},{z(r[4])},{z(r[5])},{z(r[6])},{z(r[3])}')
open(D + 'hourly_1222_raw.txt', 'w').write('\n'.join(out) + '\n')
# 商品別・日別の注文
out = ['# 12/23 00時台取得。FROM sales SHOW orders, gross_sales, discounts, net_items_sold GROUP BY product_title, day SINCE 2026-12-21 UNTIL 2026-12-22。date,name,orders,gross,disc,items（VIP特典の行は除いた）']
for t, d, o, g, dc, q in json.load(open(D + 'orders_by_product_1221_1222_raw.json'))['rows']:
    if not t or t.startswith('VIP特典'): continue
    if int(o) == 0 and int(g) == 0: continue
    out.append(','.join([d, nm(t), o, g, str(-int(dc)), q]))
open(D + 'orders_by_product_1221_1222.txt', 'w').write('\n'.join(out) + '\n')
# VIP特典の行（7,000円以上の注文を graphql で取り、2個以上の注文は ShopifyQL で数えた）
import datetime
VIP = {'15420006727922', '15412971831538'}; SHIP = '8934499582194'
bv = json.load(open(D + 'bands_vip_1222_raw.json'))['data']; nodes = bv['vip']['nodes']; assert len(nodes) == bv['b7']['count']
multi = json.load(open(D + 'multi_orders_1222_raw.json'))['rows']
UNDER = [r for r in multi if int(r[2]) + int(r[3]) < 7000]
assert [(r[1], r[2], r[3]) for r in UNDER] == [('2', '7960', '-1796')], UNDER   # 快適マジックインソール 2個・10%OFF＋1,000円クーポン（VIP特典の次回クーポン）で 6,164円の1件だけ。下の一覧（7,000円以上）には出ない
out = [f'# 12/23 00時台取得。graphql orders（created_at 12/22 00:00〜24:00 JST・current_total_price>=7000・{len(nodes)}件）。2個以上の注文は ShopifyQL で {len(multi)}件（うち1件は 1,000円クーポンで 6,164円＝この一覧には無い）: name,JSTの時刻,個数,合計,VIP行の有無,形']
for o in nodes:
    li = [(l['product']['id'].split('/')[-1], l['quantity']) for l in o['lineItems']['nodes']]
    real = [(p, q) for p, q in li if p not in VIP and p != SHIP]; q = sum(x[1] for x in real); tot = float(o['currentTotalPriceSet']['shopMoney']['amount'])
    t = (datetime.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)); assert t.strftime('%Y-%m-%d') == '2026-12-22', t
    shape = f'{q}個の1行' if len(real) == 1 else ('同じ商品を' + '・'.join(str(x[1]) for x in real) + '個ずつ' + f'{len(real)}行' if len({p for p, _ in real}) == 1 else f'別の商品 {len(real)}行')
    out.append(f"{o['name']},{t.strftime('%H:%M')},{q},{tot:.0f},{int(any(p in VIP for p, _ in li))},{shape}")
open(D + 'vip_line_1222_raw.txt', 'w').write('\n'.join(out) + '\n')
sd = json.load(open(P + 'sess_daily_1004_1221.json')); r = json.load(open(D + 'sess_1222_raw.json'))['rows'][0]
assert sd['rows'][-1][0] == '2026-12-21'; sd['rows'].append(['2026-12-22'] + r); json.dump(sd, open(D + 'sess_daily_1004_1222.json', 'w'), ensure_ascii=False)
for d in ads: print(d, '広告費', sum(c[0] for c in camp[d].values()), 'キャンペーン', len(camp[d]))
print(open(D + 'vip_line_1222_raw.txt').read())
