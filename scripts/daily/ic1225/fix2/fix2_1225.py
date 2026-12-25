# -*- coding: utf-8 -*-
"""12/25 16時台 ユーザー「その二つの改善策おしえて」: スマートノーズEMS美顔器 v2 と 高見えレザードアポケット v2 を年代で分ける（Meta 計上・12/25 は途中）"""
import json, glob, os, math
src='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54.jsonl'
want={'601590f1a1de':'after_1217_1225','1068767f6189':'before_1115_1216'}
D={}
for l in open(src,encoding='utf-8'):
    if not any(k in l for k in want): continue
    try: m=json.loads(l)
    except Exception: continue
    for c in (m.get('message',{}).get('content') or []):
        if not isinstance(c,dict) or c.get('type')!='tool_result': continue
        t=c.get('content'); t=t if isinstance(t,str) else ''.join(x.get('text','') for x in t if isinstance(x,dict))
        for k,n in want.items():
            if k in t and t.startswith('{"success"'): D[n]=json.loads(t)['data']['data']
here='scripts/daily/ic1225/fix2/'
for n,t in D.items(): open(here+f'meta_age_{n}.txt','w').write(t+'\n')
def rows(t):
    for l in t.splitlines()[1:]:
        p=l.strip().split(','); yield p[0],p[1],p[2],[0 if x=='null' else float(x) for x in p[3:]]
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(int(k)+1))
out=[]
G={'18〜34歳':('18-24','25-34'),'35〜44歳':('35-44',),'45歳以上':('45-54','55-64','65+')}
for c,nm in (('ノーズ','スマートノーズEMS美顔器 v2'),('ドアポケット','高見えレザードアポケット v2')):
    out.append('■ '+nm)
    for w in ('before_1115_1216','after_1217_1225'):
        T=[0]*6
        for g,a in list(G.items())+[('全部',None)]:
            s=[0]*6
            for cc,age,gen,v in rows(D[w]):
                if c in cc and (a is None or age in a): s=[x+y for x,y in zip(s,v)]
            if a is None: T=s
            co,im,cl,v3,at,pu=s
            if cl: out.append(f"  {w}｜{g}｜広告費 {co:,.0f}｜1人 {co/cl:.0f}円｜CPM {co/im*1000:,.0f}｜CTR {cl/im:.2%}｜3秒 {v3/im:.0%}｜見た人が押す {cl/v3:.1%}｜カート {at/cl:.1%}｜買った {pu:.0f}/{cl:.0f}＝{pu/cl:.1%}｜1件売る広告費 {co/pu if pu else 0:,.0f}円")
    # 性別
    for w in ('before_1115_1216','after_1217_1225'):
        for g in ('female','male'):
            s=[0]*6
            for cc,age,gen,v in rows(D[w]):
                if c in cc and gen==g: s=[x+y for x,y in zip(s,v)]
            co,im,cl,v3,at,pu=s
            out.append(f"  {w}｜{'女性' if g=='female' else '男性'}｜広告費 {co:,.0f}｜1人 {co/cl:.0f}円｜CTR {cl/im:.2%}｜見た人が押す {cl/v3:.1%}｜カート {at/cl:.1%}｜買った {pu:.0f}/{cl:.0f}＝{pu/cl:.1%}｜1件 {co/pu if pu else 0:,.0f}円")
open(here+'fix2_1225.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
