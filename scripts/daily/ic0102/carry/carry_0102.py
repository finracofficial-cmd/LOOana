# -*- coding: utf-8 -*-
"""1/2 ユーザー「前日赤字の商品が次の日復活することとか、悪くなり続けるとかの相関を知りたい」＝商品×日の倍率（粗利÷自分の広告費）。10/25〜1/1・1日の広告費3,000円以上・12/14（Metaの障害）を除く"""
import io,contextlib,collections,datetime,statistics as st,math,os
os.chdir('/home/user/LOOana'); g={}
with contextlib.redirect_stdout(io.StringIO()): exec('\n'.join(l for l in open('scripts/daily/w1223.py',encoding='utf-8').read().split('\n') if '広告費 照合' not in l),g)  # 12/23 は o1229 の確定値を使うので暫定の照合は外す
R=collections.defaultdict(dict)
for d in [d for d in g['ALLD'] if '2026-10-25'<=d<='2026-12-22']:
    g['WIN']['y'+d]=[d]; N,DC,Q,K=g['agg']([d],'y'+d)
    for n in N:
        a=g['A']([d],n)
        if a: R[n][d]=(N.get(n,0)-K.get(n,0),a)
def rev(path,keep):
    s=open(path,encoding='utf-8').read(); ns={}
    with contextlib.redirect_stdout(io.StringIO()): exec(s.split("\nout=[]; p=")[0],ns)
    for (d,t),a in list(ns['AD'].items()):
        if d in keep and a>0 and 'カタログ' not in t: R[t][d]=(ns['P'][d,t][3],a)
rev('scripts/daily/o1229/review_1230.py',{'2026-12-23','2026-12-24','2026-12-25'})
rev('scripts/daily/o0101/review_0102.py',{f'2026-12-{d}' for d in range(26,32)}|{'2027-01-01'})
R={n:{d:v for d,v in x.items() if d!='2026-12-14'} for n,x in R.items() if 'カタログ' not in n}
nx=lambda d,k=1:(datetime.date.fromisoformat(d)+datetime.timedelta(k)).isoformat()
ok=lambda n,d: d in R[n] and R[n][d][1]>=3000
rt=lambda n,d: R[n][d][0]/R[n][d][1]
out=[]
def p(*a): out.append(' '.join(map(str,a))); print(out[-1])
alld=[(n,d) for n in R for d in R[n] if ok(n,d)]
p('商品×日',len(alld),'商品',len({n for n,_ in alld}),'赤字の日',f'{sum(rt(*x)<1 for x in alld)/len(alld):.0%}','最後の日',max(d for _,d in alld))
def pool(v): return sum(R[n][d][0] for n,d in v)/sum(R[n][d][1] for n,d in v)
def nxt(lab,f):
    v=[(n,nx(d)) for n,d in alld if f(n,d) and ok(n,nx(d))]
    q=[(n,d) for n,d in alld if f(n,d)]
    if len(v)<5: p(f'  {lab}: {len(v)}回だけ'); return
    k=sum(rt(*x)<1 for x in v); p(f'  {lab}: {len(v)}回 → 次の日も赤字 {k/len(v):.0%}・黒字に戻った {1-k/len(v):.0%}・次の日の倍率 {pool(v):.2f}（広告が止まったなどで次の日が無い {len(q)-len(v)}回）')
red=lambda n,d: ok(n,d) and rt(n,d)<1
p('■ 前日 → 次の日'); nxt('前日 黒字',lambda n,d:not red(n,d)); nxt('前日 赤字',red)
nxt('前日 大赤字（倍率0.5未満）',lambda n,d:rt(n,d)<.5); nxt('前日 とても良い（2.0以上）',lambda n,d:rt(n,d)>=2)
nxt('2日続けて赤字',lambda n,d:red(n,d) and red(n,nx(d,-1))); nxt('3日続けて赤字',lambda n,d:all(red(n,nx(d,-k)) for k in range(3)))
nxt('4日以上続けて赤字',lambda n,d:all(red(n,nx(d,-k)) for k in range(4)))
def r7(n,d):
    v=[(n,nx(d,-k)) for k in range(7) if nx(d,-k) in R[n]]
    return pool(v) if len(v)>=5 else None
p('■ 前日赤字を、7日（前日まで）の倍率で分ける')
for lab,a,b in (('7日 1.5以上',1.5,99),('7日 1.25〜1.5',1.25,1.5),('7日 1.0〜1.25',1,1.25),('7日 1.0未満',0,1)):
    nxt('前日赤字 × '+lab,lambda n,d:red(n,d) and r7(n,d) is not None and a<=r7(n,d)<b)
    nxt('前日黒字 × '+lab,lambda n,d:not red(n,d) and r7(n,d) is not None and a<=r7(n,d)<b)
p('■ ルールA2の形（7日の倍率1.38未満＝利益率およそ20%未満）')
B2=lambda n,d:red(n,d) and red(n,nx(d,-1))
for lab,f in (('2日続けて赤字 × 7日20%未満',lambda n,d:B2(n,d) and r7(n,d) is not None and r7(n,d)<1.38),('2日続けて赤字 × 7日20%以上',lambda n,d:B2(n,d) and r7(n,d) is not None and r7(n,d)>=1.38),('赤字は1日だけ × 7日20%未満',lambda n,d:red(n,d) and not red(n,nx(d,-1)) and r7(n,d) is not None and r7(n,d)<1.38)): nxt(lab,f)
# 相関（商品ごとの平均を引く）
def corr(x,y):
    a,b=st.mean(x),st.mean(y); return sum((i-a)*(k-b) for i,k in zip(x,y))/math.sqrt(sum((i-a)**2 for i in x)*sum((k-b)**2 for k in y))
m={n:st.mean(rt(n,d) for d in R[n] if ok(n,d)) for n in R if sum(ok(n,d) for d in R[n])>=10}
v=[(rt(n,d)-m[n],rt(n,nx(d))-m[n]) for n,d in alld if n in m and ok(n,nx(d))]
p('■ 相関（10日以上出した商品・商品ごとの平均との差どうし）',len(m),'商品',len(v),'組: 前日→次の日',f'{corr(*zip(*v)):+.2f}')
def n3(n,d):
    w=[(n,nx(d,k)) for k in (1,2,3)]; return pool(w) if all(ok(*x) for x in w) else None
for lab,f in (('前日だけ',lambda n,d:rt(n,d)),('4日',lambda n,d:pool([(n,nx(d,-k)) for k in range(4)]) if all(ok(n,nx(d,-k)) for k in range(4)) else None),('7日',r7)):
    v=[(f(n,d),n3(n,d)) for n,d in alld]; v=[x for x in v if None not in x]; p(f'  {lab} → そのあと3日の倍率: 相関 {corr(*zip(*v)):+.2f}（{len(v)}組）')
p('■ そのあと3日の合計の倍率')
def g3(lab,f):
    v=[(n,d) for n,d in alld if f(n,d) and n3(n,d) is not None]; w=[(n,nx(d,k)) for n,d in v for k in (1,2,3)]
    if v: p(f'  {lab}: {len(v)}回・{len({n for n,_ in v})}商品 → 3日の合計 {pool(w):.2f}・3日の合計が赤字 {sum(n3(*x)<1 for x in v)/len(v):.0%}')
g3('全部の日',lambda n,d:True); g3('前日 黒字',lambda n,d:not red(n,d)); g3('前日 赤字',red); g3('2日続けて赤字',B2); g3('2日続けて赤字 × 7日20%未満',lambda n,d:B2(n,d) and r7(n,d) is not None and r7(n,d)<1.38)
g3('3日以上続けて赤字',lambda n,d:all(red(n,nx(d,-k)) for k in range(3)))
for lab,a,b in (('7日 1.5以上',1.5,99),('7日 1.25〜1.5',1.25,1.5),('7日 1.0〜1.25',1,1.25),('7日 1.0未満',0,1)): g3(lab,lambda n,d:r7(n,d) is not None and a<=r7(n,d)<b)
p('■ 続いた赤字の長さ（かたまりの数）'); L=collections.Counter()
for n in R:
    for d in R[n]:
        if red(n,d) and not red(n,nx(d,-1)):
            k=1
            while red(n,nx(d,k)): k+=1
            L[k]+=1
p('  ',dict(sorted(L.items())))
# ② 1人呼ぶ値段
import json
D=collections.defaultdict(lambda:[0,0,0]); S=collections.defaultdict(dict); N={}
for l in json.load(open('scripts/daily/ic0102/carry/meta_adset_1215_0101_raw.json'))['data']['data'].splitlines()[1:]:
    d,i,n,c,im,k=[x.strip().strip('"\\') for x in l.split(',')]; z=lambda x:0.0 if x=='null' else float(x); t=(z(c),z(im),z(k)); N[i]=n
    for j in range(3): D[d][j]+=t[j]
    if t[1]>0: S[i][d]=t
ds=sorted(D); full=[i for i in S if len(S[i])==len(ds) and all(S[i][d][2]>10 for d in ds)]
p('■ 1人呼ぶ値段（アカウント）と、18日ずっと出ている広告セットどうし',[N[i] for i in full]); w={i:sum(S[i][d][1] for d in ds) for i in full}
for d in ds:
    c,i,k=D[d]; cp=sum(w[x]*S[x][d][0]/S[x][d][1] for x in full)/sum(w.values())*1000; ct=sum(w[x]*S[x][d][2]/S[x][d][1] for x in full)/sum(w.values())
    p(f"  {d[5:]} {'月火水木金土日'[datetime.date.fromisoformat(d).weekday()]} 費{c:,.0f} 1,000回{c/i*1000:,.0f}円 押す{k/i:.2%} 1人{c/k:.0f}円 人{k:.0f} ｜同じ広告 1,000回{cp:,.0f}円 押す{ct:.2%} 1人{cp/ct/1000:.0f}円")
open('scripts/daily/ic0102/carry/carry_0102.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
