# 12/22 14:40 ユーザー「今時点のパフォーマンスどう？」: 0時〜14:40 の途中の数字を商品ごとに（注文・個数は Shopify・広告費は Meta）
import json, re, collections
R='/home/user/LOOana/'
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=dict(g['COST'])
D=json.load(open('shop_1440_raw.json')); D=D.get('data',D)
def nm(t):
    t=re.sub(r'【.*?】','',t or '').replace('LOOTY','').strip(); return t
P=collections.OrderedDict()
for r in D['po']['tableData']['rows']:
    n=nm(r['product_title'])
    if not n or n.startswith('VIP'): continue
    P[n]=[int(r['orders']),int(r['net_items_sold']),float(r['gross_sales'])+float(r['discounts']),0.0]
NANO={'ピュアホワイト':757,'セージグリーン':757,'マットブラック':740}
for r in D['pv']['tableData']['rows']:
    n=nm(r['product_title'])
    if n not in P: continue
    v=r['product_variant_title']; q=int(r['net_items_sold'])
    if n=='ナノガラス脱毛パッド': c=NANO[v]
    elif n=='クリア仕上げガラスクロス': c={'ブラック / 30x30cm':757}[v]
    else: c=COST[n]; c=c if isinstance(c,(int,float)) else None
    assert c, (n,v,COST.get(n)); P[n][3]+=q*c
A=collections.OrderedDict()
for l in json.load(open('meta_adset_1222_1440_raw.json'))['data']['data'].splitlines()[1:]:
    x=l.strip().split(','); x=[('0' if y=='null' else y) for y in x]
    a=A.setdefault(x[1].strip('"'),[0,0,0]); a[0]+=int(x[3]); a[1]+=int(x[4]); a[2]+=int(x[5])
M={'クリアビューレインガードフィルムv2':'クリアビューレインガードフィルム','スマートノーズEMS美顔器v2':'スマートノーズEMS美顔器','快適マジックインソール v4':'快適マジックインソール','高見えレザードアポケットv2':'高見えレザードアポケット'}
# この時刻までの注文（12/15〜12/21 の1日平均・0〜13時台）は today_h14 の表から
base={}
for l in open('today_h14_1222.txt',encoding='utf-8'):
    m=re.match(r'\s+(.+?): \d+注文 .*｜([\d.]+)・(\d+)\s*$',l)
    if m: base[m[1]]=(float(m[2]),int(m[3]))
rows=[]; ga=sp=0
for c,a in A.items():
    n=M.get(c,c); p=P.get(n,[0,0,0.0,0.0]); gp=p[2]-p[3]
    rows.append((gp-a[0],n,p,a,gp)); ga+=gp; sp+=a[0]
for n,p in P.items():
    if n not in [r[1] for r in rows]: rows.append((p[2]-p[3],n,p,[0,0,0],p[2]-p[3])); ga+=p[2]-p[3]
out=['今日 0時〜14:40（途中）: 商品｜注文（個数）｜売上｜広告費（クリック・1人）｜粗利÷広告費｜利益｜この時刻までのふだんの注文（12/15〜21 の1日平均・昨日）']
for pr,n,p,a,gp in sorted(rows,reverse=True):
    b=base.get(n)
    out.append(f"  {n}｜{p[0]}（{p[1]}個）｜{p[2]:,.0f}｜{a[0]:,}（{a[2]}・{a[0]/a[2] if a[2] else 0:.0f}円）｜{gp/a[0] if a[0] else 0:.2f}｜{pr:+,.0f}｜{b if b else '-'}")
tot=sum(p[2] for p in P.values()); od=16
out.append(f"  合計: 売上 {tot:,.0f}・粗利 {ga:,.0f}・広告費 {sp:,}・倍率 {ga/sp:.2f}・利益 {ga-sp:+,.0f}（決済手数料は引く前）・クリック {sum(a[2] for a in A.values())}")
H=[l.strip().split(',') for l in json.load(open('meta_hourly_today_1437_raw.json'))['data']['data'].splitlines()[1:]]
f=lambda x:0 if x=='null' else int(x)
for n,s,e in (('0〜10時台',0,11),('11〜13時台',11,14)):
    z=[sum(f(r[i]) for r in H[s:e]) for i in range(2,9)]
    out.append(f"  広告の側 {n}: 広告費 {z[0]:,}・見せる値段 {z[0]/z[1]*1000:,.0f}・押す割合 {z[2]/z[1]:.2%}・1人 {z[0]/z[2]:.0f}円・ページに着いた÷クリック {z[4]/z[2]:.2f}・見た人が押す {z[2]/z[3]:.1%}")
open('now_1440.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
