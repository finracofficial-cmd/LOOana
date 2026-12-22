# -*- coding: utf-8 -*-
# 12/22: 「2日続けて、来た人の買い方から見込む件数をこれだけ下回る」ことは、店のどれかの商品でどのくらいの頻度で起きているか（10/30〜12/20・広告の印つきの注文）
import csv, collections, math, datetime
R='/home/user/LOOana/data/daily/'
clk=collections.defaultdict(lambda: collections.defaultdict(float)); ad2c={}
for r in csv.DictReader(open(R+'daily_ad_video.csv')):
    clk[r['campaign']][r['date']]+=float(r['link_clicks'] or 0); ad2c[r['ad_id']]=r['campaign']
rows=list(csv.DictReader(open(R+'daily_utm_content.csv')))
vote=collections.defaultdict(collections.Counter)
for r in rows:
    if r['utm_content'] in ad2c: vote[r['utm_campaign']][ad2c[r['utm_content']]]+=1
cid={k:v.most_common(1)[0][0] for k,v in vote.items()}; cid['6966272711008']='カタログ全部（テスト）'
o=collections.defaultdict(lambda: collections.defaultdict(int))
for r in rows:
    c=cid.get(r['utm_campaign'])
    if c: o[c][r['date']]+=int(r['orders'])
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
D=lambda s,n: (datetime.date.fromisoformat(s)+datetime.timedelta(days=n)).isoformat()
hit=[]; n=0; exp=0
for c in o:
    for i in range(0,60):
        d=D('2026-11-13',i)
        if d>'2026-12-21': break
        w=[D(d,-1),d]
        if '2026-12-14' in w: continue
        pre=[D(d,-1-j) for j in range(1,15)]
        pc=sum(clk[c][x] for x in pre); po=sum(o[c][x] for x in pre); ck=sum(clk[c][x] for x in w)
        if pc<200 or ck<50 or po<8: continue
        m=ck*po/pc
        if m<5: continue
        k=sum(o[c][x] for x in w); n+=1
        q=le(k,m)
        if q<=0.03: hit.append((d,c,k,round(m,1),round(q*100,1)))
print('見た2日ずつの窓', n, '商品', len({c for c in o}))
last=None; ev=[]
for h in sorted(hit,key=lambda x:(x[1],x[0])):
    if ev and ev[-1][1]==h[1] and h[0]<=D(ev[-1][0],2): ev[-1]=h if h[4]<ev[-1][4] else ev[-1]; continue
    ev.append(h)
ev.sort()
out=[f'2日ずつの窓 {n}個（11/13〜12/21・見込み5件以上・12/14 除く）で、見込みを大きく下回った落ち込み（この数以下が3%以下・続いた窓は1回と数える）: {len(ev)}回']+[f'  〜{h[0][5:]} {h[1]}: 注文 {h[2]}（見込み {h[3]}・この数以下 {h[4]}%）' for h in ev]
open('howoften_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
