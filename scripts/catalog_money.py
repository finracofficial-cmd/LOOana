# -*- coding: utf-8 -*-
"""カタログ全部（テスト）を商品ごとに「使った広告費」と「印つきで売れた粗利」で見る（12/25〜。外す・残すは人数ではなくこれで決める）
使い方: python3 scripts/catalog_money.py <Shopify raw（別名 s30）> <Meta の商品別 raw> [保存先]
 s30: FROM sales SHOW orders, net_items_sold, gross_sales, discounts WHERE order_utm_campaign = '6966272711008' GROUP BY product_title SINCE <30日前> UNTIL <昨日> LIMIT 60
 Meta: fields product_id,cost,impressions,link_clicks・filters "adcampaign_name =@ カタログ AND cost > 700"・同じ期間（700円未満の行は入らない）
 印つきで売れた商品と、見せた商品は同じとは限らない（別の商品を見て買った人もいる）"""
import json,re,csv,collections,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COST=eval(re.search(r'^COST = (\{.*?\})',open(R+'/scripts/product_tabs.py',encoding='utf-8').read(),re.S|re.M)[1]); COST.update({'ナノガラス脱毛パッド':749,'優先配送':0,'完全遮光・形状記憶・晴雨兼用・UV日傘':1309})
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
C=collections.defaultdict(lambda:[0.,0]); S=collections.defaultdict(lambda:[0,0.])
for l in json.load(open(sys.argv[2]))['data']['data'].split('\n')[1:]:
    if not l.strip(): continue
    c=next(csv.reader([l.strip()])); z=nm(c[0].split(', ',1)[1]); C[z][0]+=float(c[1]); C[z][1]+=int(c[3])
d=json.load(open(sys.argv[1])); d=d.get('data',d)
for r in d['s30']['tableData']['rows']:
    if not r['product_title'] or 'VIP' in r['product_title']: continue
    z=nm(r['product_title']); u=int(r['net_items_sold']); g=float(r['gross_sales'])+float(r['discounts'])
    assert z in COST,('原価なし',z); S[z][0]+=u; S[z][1]+=g-u*COST[z]
out=[]; T=[0,0]
for z in sorted(set(C)|set(S),key=lambda z:S[z][1]-C[z][0]):
    (c,k),(u,g)=C[z],S[z]; T[0]+=c; T[1]+=g
    out.append(f"{'▼' if c>=3000 and g/c<1 else '　'}{z}｜広告費 {c:,.0f}（押した {k}人・1人 {c/k if k else 0:.0f}円）｜売れた {u}個｜倍率 {(f'{g/c:.2f}' if c else '—')}｜{g-c:+,.0f}円")
out.append(f"合計 広告費 {T[0]:,.0f}・粗利 {T[1]:,.0f}・{T[1]/T[0]:.2f}")
x='\n'.join(out); print(x)
if len(sys.argv)>3: open(sys.argv[3],'w',encoding='utf-8').write(x+'\n')
