# -*- coding: utf-8 -*-
# 美容の2商品: いつから・だれが買わなくなったか（Meta 11/04〜12/22 19時ごろ・日×年代・Meta 計上）
import json, collections, datetime, math, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
t=json.load(open(D+'meta_beauty_day_age_1104_1222_raw.json',encoding='utf-8'))['data']['data'].splitlines()[1:]
Y={'18-24','25-34'}; O={'45-54','55-64','65+'}
R=collections.defaultdict(lambda:[0.0]*5)   # (日, 商品, 年代の組) → 広告費, 表示, クリック, カート, 購入
for l in t:
    p=[('0' if x=='null' else x) for x in l.strip().split(',')]
    if p[2]=='Unknown': continue
    g='若' if p[2] in Y else ('上' if p[2] in O else '中')
    for i in range(5): R[(p[0],p[1],g)][i]+=float(p[3+i])
N,M='ナノガラス脱毛パッド','スマートノーズEMS美顔器v2'
def s(d0,d1,c,g):
    v=[0.0]*5
    for (d,a,b),x in R.items():
        if d0<=d<=d1 and a in c and b in g:
            for i in range(5): v[i]+=x[i]
    return v
out=['■ 週ごと（Meta 計上・クリック100人あたり。カート／購入）｜18〜34歳｜35〜44歳｜45歳以上']
W=[('2026-11-04','2026-11-10'),('2026-11-11','2026-11-17'),('2026-11-18','2026-11-24'),('2026-11-25','2026-12-01'),('2026-12-02','2026-12-08'),('2026-12-09','2026-12-14'),('2026-12-15','2026-12-22')]
for c,nm in (({N},N),({M},M),({N,M},'2商品')):
    out.append(' '+nm)
    for a,b in W:
        cells=[]
        for g in ('若','中','上'):
            v=s(a,b,c,{g})
            cells.append(f"{v[2]:,.0f}人 {v[3]/v[2]*100:4.1f}／{v[4]/v[2]*100:4.2f}% 1件 {v[0]/v[4]:,.0f}円" if v[4] else (f"{v[2]:,.0f}人 購入0" if v[2] else '—'))
        w=s(a,b,c,{'若','中','上'}); y=s(a,b,c,{'若'})
        if w[0]: out.append(f"  {a[5:]}〜{b[5:]}: "+'｜'.join(cells)+f"｜若い層の広告費の割合 {y[0]/w[0]:.0%}")
# 8日ずつずらした窓で、12/15〜22 がどのくらい珍しいか
def win(c,g,n=8):
    d=datetime.date(2026,11,4); r=[]
    while d+datetime.timedelta(n-1)<=datetime.date(2026,12,14):
        v=s(str(d),str(d+datetime.timedelta(n-1)),c,g)
        if v[2]>200: r.append((v[4]/v[2]*100,v[3]/v[2]*100,str(d)[5:]))
        d+=datetime.timedelta(1)
    return r
out.append('■ 8日の窓（11/04〜12/14 の中でずらした窓）と 12/15〜12/22 の比べ')
for c,nm in (({N},N),({M},M),({N,M},'2商品')):
    for g,u in (({'若'},'18〜34歳'),({'中','上'},'35歳以上')):
        w=win(c,g); v=s('2026-12-15','2026-12-22',c,g); p=v[4]/v[2]*100; a=v[3]/v[2]*100
        out.append(f"  {nm}・{u}: 購入 {p:.2f}%（窓 {min(x[0] for x in w):.2f}〜{max(x[0] for x in w):.2f}・これ以下の窓 {sum(x[0]<=p for x in w)}/{len(w)}）｜カート {a:.1f}%（窓 {min(x[1] for x in w):.1f}〜{max(x[1] for x in w):.1f}・これ以下 {sum(x[1]<=a for x in w)}/{len(w)}）")
# 若い層と45歳以上で、下がり方が違うと言えるか（11/25〜12/14 → 12/15〜22）
def lr(g):
    a,b=s('2026-11-25','2026-12-14',{N,M},g),s('2026-12-15','2026-12-22',{N,M},g)
    return math.log((b[4]/b[2])/(a[4]/a[2])),1/a[4]+1/b[4],a,b
ry,vy,ay,by=lr({'若'}); ro,vo,ao,bo=lr({'中','上'})
out.append(f"■ 下がり方の差: 18〜34歳 ×{math.exp(ry):.2f}・35歳以上 ×{math.exp(ro):.2f}・差の大きさ z {(ry-ro)/math.sqrt(vy+vo):+.1f}")
tot=sum((b[2]*a[4]/a[2]-b[4]) for a,b in ((ay,by),(ao,bo)))
out.append(f"  足りない購入（Meta 計上）{tot:.0f}件のうち 18〜34歳 {by[2]*ay[4]/ay[2]-by[4]:.0f}件")
# 配信面
def pl(f):
    r=collections.defaultdict(lambda:[0.0]*5)
    for l in json.load(open(D+f,encoding='utf-8'))['data']['data'].splitlines()[1:]:
        p=[('0' if x=='null' else x) for x in l.strip().split(',')]
        k='リール' if 'reels' in p[2] else ('フィード' if p[2]=='feed' else ('ストーリーズ' if 'stories' in p[2] else 'ほか'))
        for i in range(5): r[(p[0],k)][i]+=float(p[3+i]); r[('2商品',k)][i]+=float(p[3+i])
    return r
PA,PB=pl('meta_beauty_place_1125_1213_raw.json'),pl('meta_beauty_place_1215_1222_raw.json')
out.append('■ 配信面（11/25〜12/13 → 12/15〜22）: 広告費の割合｜カート÷クリック｜購入÷クリック')
for c in (N,M,'2商品'):
    ta=sum(v[0] for k,v in PA.items() if k[0]==c); tb=sum(v[0] for k,v in PB.items() if k[0]==c)
    for k in ('リール','フィード','ストーリーズ'):
        a,b=PA[(c,k)],PB[(c,k)]
        out.append(f"  {c}・{k}: {a[0]/ta:.0%}→{b[0]/tb:.0%}｜{a[3]/a[2]*100:.1f}→{b[3]/b[2]*100:.1f}%｜{a[4]/a[2]*100:.2f}→{b[4]/b[2]*100:.2f}%（{a[2]:,.0f}→{b[2]:,.0f}クリック・見込み {b[2]*a[4]/a[2]:.0f}→{b[4]:.0f}件）")
open(D+'young_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
