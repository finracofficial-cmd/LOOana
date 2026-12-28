# -*- coding: utf-8 -*-
"""12/28 ユーザー「今がどうで今後はどうなるのか、最適な打ち手」: 7/20 の週〜12/21 の週を月〜日で並べる（保存済みファイル＋Shopify 週ごとの来訪）"""
import csv,collections,datetime,json
R='/home/user/LOOana/'; out=[]; P=lambda s: out.append(s)
NET=collections.defaultdict(int); PN=collections.defaultdict(int); AD=collections.defaultdict(float); CL=collections.Counter(); IM=collections.Counter(); PU=collections.Counter(); V3=collections.Counter()
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv')): NET[r['date']]+=int(r['gross'])-int(r['disc'])
for r in csv.DictReader(open(R+'data/daily/daily_ad.csv')): AD[r['date']]+=float(r['cost'])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')): CL[r['date']]+=int(r['link_clicks'] or 0); IM[r['date']]+=int(r['imp'] or 0)
src=open(R+'scripts/product_tabs.py').read()
g=dict(csv=csv,collections=collections,datetime=datetime,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
CO=collections.defaultdict(float); SER={}
for n in g['S']:
    SER[n]={r['date']:r for r in g['series'](n)}
    for r in SER[n].values(): CO[r['date']]+=r['cost'] or 0
k0=list(SER)[0]; ks=list(list(SER[k0].values())[0]); print(ks)
W=json.load(open(R+'scripts/daily/ic1228/h08/shop_week_raw.json'))['data']
SW={r['week']:r for r in W['w']['tableData']['rows']}; OW={r['week']:r for r in W['ow']['tableData']['rows']}
P('週（月〜日）｜利益/日｜広告費/日｜倍率｜CPM｜押す割合｜1人の値段｜1人の粗利｜来た人/日｜カート率｜CVR｜注文/日｜1注文の売上｜1万円/日以上の商品')
T={}
d0=datetime.date(2026,7,20)
while d0<=datetime.date(2026,12,21):
    w=[(d0+datetime.timedelta(i)).isoformat() for i in range(7)]; k=d0.isoformat()
    ad=sum(AD[d] for d in w); net=sum(NET[d] for d in w); gp=net-sum(CO[d] for d in w); c=sum(CL[d] for d in w); im=sum(IM[d] for d in w); s=SW[k]; o=int(OW[k]['orders'])
    big=[]
    for n,x in SER.items():
        p=sum((x[d].get('profit') or 0) for d in w if d in x) if 'profit' in ks else None
        if p is not None and p/7>=10000: big.append((round(p/7),n))
    v=int(s['sessions'])
    T[k]=dict(p=(gp-ad)/7,ad=ad/7,r=gp/ad,cpc=ad/c,gpc=gp/c,cl=c/7,big=big)
    P(f"{k[5:]}｜{(gp-ad)/7:,.0f}｜{ad/7:,.0f}｜{gp/ad:.2f}｜{1000*ad/im:,.0f}｜{c/im:.2%}｜{ad/c:.0f}｜{gp/c:.0f}｜{v/7:,.0f}｜{int(s['sessions_with_cart_additions'])/v:.2%}｜{int(s['sessions_that_completed_checkout'])/v:.2%}｜{o/7:.0f}｜{net/o:,.0f}｜{len(big)}本 "+('・'.join(n for _,n in sorted(big,reverse=True)) if d0>=datetime.date(2026,11,2) else ''))
    d0+=datetime.timedelta(7)
P('検算 12/26・12/27 の利益: '+'・'.join(f"{NET[d]-CO[d]-AD[d]:,.0f}" for d in ('2026-12-26','2026-12-27'))+'（報告済み 6,216・71,836）')
json.dump(T,open('/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/long.json','w'),ensure_ascii=False)
open(R+'scripts/daily/ic1228/h08/long_1228.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
