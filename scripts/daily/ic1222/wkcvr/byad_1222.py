# 同じ商品ページでも、どの広告から来たかで買う割合がどれだけ違うか（印つきの注文 ÷ リンククリック・11/01〜12/21）
import csv,collections,math,re,ast
R='/home/user/LOOana/'; src=open(R+'scripts/start_here.py',encoding='utf-8').read()
m=re.search(r'^ALIAS\s*=\s*(\{.*?\})',src,re.S|re.M); AL=eval(m.group(1),{}) 
out=[]; P=lambda s='': out.append(s)
o=collections.Counter(); c=collections.defaultdict(lambda:[0,0,0,0]); nm={}; A0,A1='2026-11-01','2026-12-21'
EX={'52575817432012':'52550574687012','52575817434812':'52550574687012','52594100228212':'52594099333012','52592442991012':'52592441998612'}
al=lambda x: EX.get(x,x)
for r in csv.DictReader(open(R+'data/daily/daily_utm_content.csv')):
    if A0<=r['date']<=A1: o[al(r['utm_content'])]+=int(r['orders'])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    if A0<=r['date']<=A1:
        x=c[r['ad_id']]; f=lambda k: float(r[k]) if r[k] else 0; x[0]+=f('cost'); x[1]+=f('link_clicks'); x[2]+=f('imp'); x[3]+=f('video_3s'); nm[r['ad_id']]=(r['campaign'],r['adset'],r['ad'])
camp=collections.defaultdict(list)
for k,x in c.items():
    if x[1]>=250: camp[nm[k][0]].append((k,x))
for cp,v in camp.items():
    if len(v)<2: continue
    P(cp)
    for k,x in sorted(v,key=lambda t:-o[t[0]]/t[1][1]):
        n=x[1]; p=o[k]/n; se=math.sqrt(max(p*(1-p),1e-9)/n); P(f"   {nm[k][1]} 広告{nm[k][2]}: {n:,.0f}人・注文 {o[k]}・100人あたり {100*p:.2f}（±{200*se:.2f}）・1人 {x[0]/n:.0f}円・見た人が押す {100*n/x[3] if x[3] else 0:.1f}%")
    a=max(v,key=lambda t:o[t[0]]/t[1][1]); b=min(v,key=lambda t:o[t[0]]/t[1][1]); pa,na,pb,nb=o[a[0]]/a[1][1],a[1][1],o[b[0]]/b[1][1],b[1][1]; p=(o[a[0]]+o[b[0]])/(na+nb)
    P(f"   → いちばん上÷いちばん下 ×{pa/pb if pb else 0:.2f}（z {(pa-pb)/math.sqrt(p*(1-p)*(1/na+1/nb)):+.1f}）")
open(R+'scripts/daily/ic1222/wkcvr/byad_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
