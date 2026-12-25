# -*- coding: utf-8 -*-
"""12/25 ユーザー「若い人は何で買わなくなったんだろう？年末でかねがなくなった？」: 18〜34歳の買い方を商品ごとに（Meta 計上・11/15〜12/16 → 12/17〜12/24）"""
import json, math, glob, os
src=sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'),key=os.path.getmtime)[-1]
want={'cadb5c2d':'after','91f746dc':'before'}; got={}
for l in open(src,encoding='utf-8'):
    if '"schedule_id' not in l and 'schedule_id' not in l: continue
    for k,n in want.items():
        if k in l and n not in got:
            try: m=json.loads(l)['message']['content']
            except Exception: continue
            for c in m if isinstance(m,list) else []:
                if c.get('type')=='tool_result':
                    x=c['content']; x=x if isinstance(x,str) else x[0]['text']
                    if x.startswith('{"success"') and k in x[:200]: got[n]=json.loads(x)['data']['data']
def P(t):
    o={}
    for l in t.splitlines()[1:]:
        a=l.strip().rsplit(',',5); n=lambda x:0 if x=='null' else float(x)
        k=a[0]
        for s in ('v2','v3','v4',' v2',' v3',' v4'):
            k=k[:-len(s)] if k.endswith(s) else k
        v=o.setdefault(k.strip(),[0,0,0,0])
        for i in range(4): v[i]+=n(a[2+i])
    return o
B,A=P(got['before']),P(got['after'])
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(int(k)+1))
out=['18〜34歳（Meta 計上）11/15〜12/16 → 12/17〜12/24: 人｜カート｜買った｜CVR｜カート率｜見込み（この数以下／以上）']
def line(n,b,a):
    e=a[1]*b[3]/b[1] if b[1] else 0
    out.append(f"{n}｜{b[1]:.0f}→{a[1]:.0f}人｜CVR {b[3]/b[1]:.1%}→{a[3]/a[1]:.1%}｜カート {b[2]/b[1]:.1%}→{a[2]/a[1]:.1%}｜買った {a[3]:.0f} ↔ 見込み {e:.1f}（以下 {le(a[3],e):.1%}・以上 {1-le(a[3]-1,e) if a[3] else 1:.1%}）｜1件 {b[0]/b[3] if b[3] else 0:,.0f}→{a[0]/a[3] if a[3] else 0:,.0f}円")
for n in ('スマートノーズEMS美顔器','ナノガラス脱毛パッド','4-in-1マルチクリーナー','W固定スマホ車載ホルダー','伸縮ガラスクリーナー','ワイド水切りワイパー','快適マジックインソール'): line(n,B[n],A[n])
s=lambda D,f:[sum(v[i] for k,v in D.items() if f(k)) for i in range(4)]
be=('スマートノーズEMS美顔器','ナノガラス脱毛パッド')
both=[k for k in A if k in B]
line('美容2つ以外（両方の期間にある商品）',s(B,lambda k:k in both and k not in be),s(A,lambda k:k in both and k not in be))
line('美容2つ以外（全部）',s(B,lambda k:k not in be),s(A,lambda k:k not in be))
line('全部',s(B,lambda k:True),s(A,lambda k:True))
open('scripts/daily/ic1225/fix2/young_1225.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
