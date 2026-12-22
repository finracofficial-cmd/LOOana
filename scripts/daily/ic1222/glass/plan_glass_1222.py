# 予算を動かした日と、そうでない日で違うか（11/1〜12/21）・これからの線
import csv, collections, datetime as dt
R='/home/user/LOOana/'; G='伸縮ガラスクリーナー'; out=[]
S=collections.defaultdict(float); A=collections.defaultdict(lambda:[0.]*4); T=collections.defaultdict(lambda:[0.]*4)
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv',encoding='utf-8')):
    if r['name']==G: S[r['date']]+=float(r['gross'])-float(r['disc'])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    if r['campaign']==G:
        v=[float(r[k] or 0) for k in('cost','imp','link_clicks','video_3s')]
        for i in range(4): A[r['date']][i]+=v[i]; T[(r['date'],r['adset'],r['ad'])][i]+=v[i]
gp=lambda d:S[d]*(1-988/3980*1.02)
# 記録に残っている予算（主＋sabu＋追加分）。変更の時刻が 0時台ならその日・それ以外は翌日から効いたとみなした日
ch={'2026-11-04':-1,'2026-11-06':1,'2026-11-07':1,'2026-11-08':-1,'2026-11-10':-1,'2026-11-11':1,'2026-11-14':1,'2026-11-18':1,'2026-11-28':-1,'2026-12-02':-1,'2026-12-04':-1,'2026-12-08':1,'2026-12-09':-1,'2026-12-10':-1,'2026-12-13':1,'2026-12-14':1,'2026-12-16':1,'2026-12-17':1,'2026-12-18':-1,'2026-12-19':-1,'2026-12-20':1,'2026-12-21':-1}
D=lambda s:dt.date.fromisoformat(s); days=[(D('2026-11-01')+dt.timedelta(i)).isoformat() for i in range(51)]
for nm,f in (('上げた日',lambda d:ch.get(d)==1),('下げた日',lambda d:ch.get(d)==-1),('動かさなかった日',lambda d:d not in ch)):
    q=[d for d in days if f(d)]; c=[sum(A[d][i] for d in q) for i in range(4)]; g=sum(gp(d) for d in q)
    out.append(f"{nm}: {len(q)}日・倍率 {g/c[0]:.2f}・見せる値段 {c[0]/c[1]*1000:,.0f}円・1人 {c[0]/c[2]:.0f}円・来た1人から残る粗利 {g/c[2]:.0f}円")
out.append(f"動かした回数: 11月 {sum(d<'2026-12' for d in ch)}日・12/1〜12/21 {sum(d>='2026-12' for d in ch)}日")
out.append('広告1本ずつ（7日ずつ）: 広告費｜見せる値段｜クリック率｜1人｜3秒まで見た｜見た人が押す')
for a,ad in ((G,'A'),(G+' sabu','A')):
    for i in range(6,-1,-1):
        e=D('2026-12-21')-dt.timedelta(7*i); q=[(e-dt.timedelta(j)).isoformat() for j in range(7)]; c=[sum(T[(d,a,ad)][k] for d in q) for k in range(4)]
        out.append(f"  {a} {ad} {q[-1][5:]}〜{q[0][5:]}: {c[0]:,.0f}｜{c[0]/c[1]*1000:,.0f}円｜{c[2]/c[1]:.2%}｜{c[0]/c[2]:.0f}円｜{c[3]/c[1]:.1%}｜{c[2]/c[3]:.1%}")
q=[d for d in days if d>='2026-12-08']; g=sum(gp(d) for d in q)/sum(A[d][2] for d in q)
q2=[d for d in days if '2026-11-23'<=d]; g2=sum(gp(d) for d in q2)/sum(A[d][2] for d in q2)
out.append(f"来た1人から残る粗利: 12/8〜21 {g:.0f}円・11/23〜12/21 {g2:.0f}円 → 1人呼ぶ値段の線（{g2:.0f}円で）: 1.0＝{g2:.0f}円・1.25＝{g2/1.25:.0f}円・1.5＝{g2/1.5:.0f}円・1.69＝{g2/1.69:.0f}円")
cpc=sum(A[d][0] for d in q)/sum(A[d][2] for d in q)
for nm,m,k in (('いま（12/8〜21）',1,1),('相場だけ11月に戻る（見せる値段 ÷1.30）',1/1.30,1),('押す割合だけ11月に戻る（÷0.88）',1,1/.88),('両方',1/1.30,1/.88),('クリック率が9月の 4.8% に戻る',1,.048/.0299)):
    c=cpc*m/k; out.append(f"  {nm}: 1人 {c:.0f}円 → 倍率 {g2/c:.2f}（広告費 1万円/日あたりの利益 {(g2/c-1)*10000:+,.0f}円）")
open('plan_glass_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
