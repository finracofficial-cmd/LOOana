# -*- coding: utf-8 -*-
"""12/25 14時 ユーザー「広告商品全部出してくれてなくない？」: 広告を出している全商品の 0時〜13:57（途中）＋昨日・7日"""
import json,re,pickle,collections
C=pickle.load(open('/tmp/rep1224w.pkl','rb'))['COST']; C=dict(C)
S=json.load(open('shop_1357_raw.json'))['data']
nm=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').strip()
NANO={'ピュアホワイト':757,'ミントグリーン':757,'マットブラック':740,'ベイビーピンク':740}
A=collections.defaultdict(lambda:[0,0,0,0])
for r in S['pz']['tableData']['rows']:
    t=r['product_title']
    if not t or 'VIP' in t: continue
    n=nm(t); q=int(r['net_items_sold']); g=float(r['gross_sales'])+float(r['discounts'])
    c=749 if n=='ナノガラス脱毛パッド' else C.get(n)
    a=A[n]; a[0]+=int(r['orders']); a[1]+=q; a[2]+=g; a[3]+=g-q*c if isinstance(c,(int,float)) else g*0.7
    if not isinstance(c,(int,float)): print('原価なし',n,c)
M=collections.defaultdict(float)
for l in json.load(open('meta_ad_1357_raw.json'))['data']['data'].split('\n')[1:]:
    p=l.strip().split(','); 
    if len(p)<7: continue
    n=re.sub(r'\s*[vV]\d.*$','',p[0]).strip(); M[n]+=float(p[3])
tot=S['tz']['tableData']['rows'][0]; ts=float(tot['gross_sales'])+float(tot['discounts'])
assert abs(sum(a[2] for a in A.values())-ts)<1, (sum(a[2] for a in A.values()),ts)
gp=sum(a[3] for a in A.values()); ad=sum(M.values())
out=[f"0時〜13:57 注文 {tot['orders']}・売上 {ts:,.0f}・粗利 {gp:,.0f}・広告費 {ad:,.0f}・倍率 {gp/ad:.2f}・利益 {gp-ad:+,.0f}"]
for n in sorted(set(A)|set(M),key=lambda n:-(A[n][3]-M.get(n,0))):
    a=A[n]; m=M.get(n,0); out.append(f"{n}｜{a[0]}｜{a[1]}｜{a[2]:,.0f}｜{m:,.0f}｜{a[3]/m if m else 0:.2f}｜{a[3]-m:+,.0f}")
open('all_1357.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
