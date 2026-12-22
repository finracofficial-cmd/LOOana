# 12/22 6商品の7日（12/15〜12/21）の売上を、注文の印（どのキャンペーンから来た注文か）で分ける
import json, re, csv, collections
R='/home/user/LOOana/'
d=json.load(open(R+'scripts/daily/ic1222/six/shop_split_1215_1221_raw.json',encoding='utf-8'))
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
PRICE={'快適マジックインソール':3980,'高見えレザードアポケット':3980,'クリアビューレインガードフィルム':3980,'ワイド水切りワイパー':3980,'伸縮ガラスクリーナー':3980,'電動スピンスクラバー':7980}
CP={'快適マジックインソール':'快適マジックインソール v4','高見えレザードアポケット':'高見えレザードアポケットv2','クリアビューレインガードフィルム':'クリアビューレインガードフィルムv2','ワイド水切りワイパー':'ワイド水切りワイパー','伸縮ガラスクリーナー':'伸縮ガラスクリーナー','電動スピンスクラバー':'電動スピンスクラバー'}
OWN={'快適マジックインソール':'52592440552412','高見えレザードアポケット':'52592748435012','クリアビューレインガードフィルム':'52587769765412','ワイド水切りワイパー':None,'伸縮ガラスクリーナー':'52565416390612','電動スピンスクラバー':'52593798714612'}
ad=collections.Counter(); cid=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    if '2026-12-15'<=r['date']<='2026-12-21':
        for n,c in CP.items():
            if r['campaign']==c or (n=='快適マジックインソール' and r['campaign'].startswith('快適マジックインソール v4')): ad[n]+=float(r['cost'])
short=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').strip()
G=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0]))
for r in d['data']['pc']['tableData']['rows']:
    v=r if isinstance(r,dict) else dict(zip([c['name'] for c in d['data']['pc']['tableData']['columns']],r))
    n=short(v['product_title']); c=v['order_utm_campaign'] or '印なし'
    gr=int(float(v['gross_sales'])); di=int(float(v['discounts'])); G[n][c][0]+=int(v['orders']); G[n][c][1]+=gr; G[n][c][2]+=gr+di
out=['# 12/22 6商品の7日（12/15〜12/21）: 売上を注文の印で分ける（個数＝値引前の売上 ÷ 売価・粗利＝値引後の売上 − 個数×原価）']
for n in PRICE:
    if n not in G: continue
    tot=[0,0,0,0]; L=[]
    for c,(o,gr,net) in sorted(G[n].items(),key=lambda kv:-kv[1][2]):
        q=gr/PRICE[n]; k=q*COST[n]; tot=[tot[0]+o,tot[1]+q,tot[2]+net,tot[3]+net-k]; own=(c==OWN[n]) or (OWN[n] is None and len(L)==0)
        L.append((c,o,q,net,net-k,own))
    ow=sum(x[4] for x in L if x[5]); a=ad[n]
    out.append(f"■ {n}: 広告費 {a:,.0f}・全部 {tot[0]}注文{tot[1]:.0f}個・売上 {tot[2]:,}・粗利 {tot[3]:,.0f}＝粗利÷広告費 {tot[3]/a:.2f}｜自分のキャンペーンの印だけ 粗利 {ow:,.0f}＝{ow/a:.2f}")
    for c,o,q,net,gp,own in L: out.append(f"   {'自分' if own else '　　'} {c}: {o}注文{q:.0f}個・売上 {net:,}・粗利 {gp:,.0f}")
open(R+'scripts/daily/ic1222/six/split_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
