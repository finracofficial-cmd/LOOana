# -*- coding: utf-8 -*-
"""12/23 14時台 ユーザー「昨日と同じ販売数ってことは効率は上がってるってこと？予算も下げてるはずなので」
今日 12/23 と昨日 12/22 を 0〜13時台どうしで並べる（14:2x の取得。今日の13時台の広告費はあとで少し増えることがある）。"""
import json, collections, re, csv, math
R='/home/user/LOOana/'; S=json.load(open('shop_h14_raw.json'))['data']; I=int; F=float; out=[]; P=lambda s='': out.append(s)
rows=lambda k: S[k]['tableData']['rows']; Y,T='2026-12-22','2026-12-23'; H=range(0,14)
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
nmf=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
NANO={'ピュアホワイト':757,'ミントグリーン':757,'セージグリーン':757,'マットブラック':740,'ピンク':740}
CL={'ブラック / 30x30cm':757,'グレー / 30x30cm':757,'ブラック / 30x20cm':717,'グレー / 30x20cm':836}
def prod(key):
    A={}
    for r in rows(key):
        t=r['product_title']
        if not t or 'VIP' in t: continue
        k=nmf(t); v=r['product_variant_title']; c=COST.get(k)
        if k=='ナノガラス脱毛パッド': c=NANO[v]
        if k=='クリア仕上げガラスクロス': c=CL[v]
        assert isinstance(c,(int,float)),(k,v)
        a=A.setdefault(k,[0,0,0.,0.]); u=I(r['net_items_sold']); a[0]+=I(r['orders']); a[1]+=u; a[2]+=F(r['gross_sales'])+F(r['discounts']); a[3]+=c*u
    return A
PT,PY=prod('pt'),prod('py')
M=collections.defaultdict(lambda:[0.,0.,0.]); C=collections.defaultdict(lambda:[0.,0.])
for l in json.load(open('meta_hourly_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); h=I(q[2][:2]); v=[0. if x=='null' else F(x) for x in q[3:6]]
    if h in H:
        for i in range(3): M[q[0]][i]+=v[i]
        C[(q[0],re.sub(r'\s*v\d+(-\d+)?$','',q[1],flags=re.I).strip())][0]+=v[0]; C[(q[0],re.sub(r'\s*v\d+(-\d+)?$','',q[1],flags=re.I).strip())][1]+=v[2]
def tot(d,A):
    se=[sum(I(r[k]) for r in rows('sh') if r['day']==d and I(r['hour_of_day']) in H) for k in ('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')]
    o=sum(I(r['orders']) for r in rows('oh') if r['day']==d and I(r['hour_of_day']) in H); sl=sum(F(r['gross_sales'])+F(r['discounts']) for r in rows('oh') if r['day']==d and I(r['hour_of_day']) in H)
    assert abs(sl-sum(a[2] for a in A.values()))<1,(d,sl,sum(a[2] for a in A.values()))
    u=sum(a[1] for a in A.values()); gp=sum(a[2]-a[3] for a in A.values()); ad,im,ck=M[d]
    return dict(来訪=se[0],カート=se[1],カート率=se[1]/se[0],注文=o,来た100人の注文=100*o/se[0],個数=u,個数_注文=u/o,売上=sl,粗利=gp,注文1件の売上=sl/o,注文1件の粗利=gp/o,広告費=ad,クリック=ck,見せる値段=1000*ad/im,押す割合=ck/im,呼ぶ値段_クリック=ad/ck,注文1件の広告費=ad/o,広告費1万円の注文=1e4*o/ad,売上_広告費=sl/ad,倍率=gp/ad,利益=gp-ad)
a,b=tot(Y,PY),tot(T,PT)
P('■ 0〜13時台どうし（途中の数字・14:2x 取得）: 昨日 12/22｜今日 12/23｜今日÷昨日')
for k in a:
    f=(lambda x:f'{x:.1%}') if k in('カート率','押す割合') else (lambda x:f'{x:,.2f}') if k in('来た100人の注文','個数_注文','売上_広告費','倍率','広告費1万円の注文') else (lambda x:f'{x:,.0f}')
    P(f"  {k}｜{f(a[k])}｜{f(b[k])}｜{('×%.2f'%(b[k]/a[k])) if a[k]>0 and b[k]>0 else '—'}")
P(f"  倍率 ×{b['倍率']/a['倍率']:.2f} ＝ 1件の粗利 ×{b['注文1件の粗利']/a['注文1件の粗利']:.2f} ÷ 1件売る広告費 ×{b['注文1件の広告費']/a['注文1件の広告費']:.2f}")
P(f"  今日の1件の粗利が昨日と同じ {a['注文1件の粗利']:,.0f}円だったら 倍率 {b['注文']*a['注文1件の粗利']/b['広告費']:.2f}・利益 {b['注文']*a['注文1件の粗利']-b['広告費']:,.0f}円")
P(f"  赤字にならない注文の数（今日の1件の粗利で） {b['広告費']/b['注文1件の粗利']:.1f}件・昨日の1件の粗利なら {b['広告費']/a['注文1件の粗利']:.1f}件")
two_y=sum(1 for n in S['oy']['nodes'] if n['createdAt']<'2026-12-22T05:00:00Z' and n['subtotalLineItemsQuantity']>=2); two_t=sum(1 for n in S['od']['nodes'] if n['subtotalLineItemsQuantity']>=2)
P(f"  2個以上（VIP特典の行を含む数で2以上）の注文: 昨日 {two_y}/{a['注文']}・今日 {two_t}/{b['注文']}")
P(); P('■ 商品ごと（0〜13時台）: 昨日 個数・粗利−広告費｜今日 個数・粗利−広告費')
for k in sorted(set(PT)|set(PY)|{x[1] for x in C},key=lambda k:-((PT.get(k,[0]*4)[2]-PT.get(k,[0]*4)[3])-C[(T,k)][0])):
    x,y=PY.get(k,[0]*4),PT.get(k,[0]*4); P(f"  {k}｜{x[1]}個・{x[2]-x[3]-C[(Y,k)][0]:+,.0f}（広告費 {C[(Y,k)][0]:,.0f}）｜{y[1]}個・{y[2]-y[3]-C[(T,k)][0]:+,.0f}（広告費 {C[(T,k)][0]:,.0f}）")
for nm,k in (('昨日',Y),('今日',T)):
    s=[(I(r['sessions']),I(r['sessions_with_cart_additions'])) for r in rows('sh') if r['day']==k and I(r['hour_of_day']) in (12,13)]; o=sum(I(r['orders']) for r in rows('oh') if r['day']==k and I(r['hour_of_day']) in (12,13))
    P(f"  12〜13時台 {nm}: 来訪 {sum(x[0] for x in s)}・カート {sum(x[1] for x in s)}（{sum(x[1] for x in s)/sum(x[0] for x in s):.1%}）・注文 {o}")
open('today_vs_yday_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
