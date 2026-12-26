# -*- coding: utf-8 -*-
"""12/26 20時台 ユーザー「metaの配信aiのもんだいってこと？」: 12/25 ↔ 12/26（12/26 は20時台までの途中）で
Meta が配った先（配置・年代×性別）が変わったか／同じ先の中で買い方が変わったか を分ける。数字は保存した raw だけ。"""
import json,collections
D='scripts/daily/ic1226/mix/'
def rows(fn):
    L=json.load(open(D+fn))['data']['data'].splitlines()[1:]
    out=[]
    for l in L:
        p=l.strip().split(',')
        out.append(p[:-5]+[0 if v in('null','') else float(v) for v in p[-5:]])
    return out
o=[]
def block(title,R,keyf):
    A=collections.defaultdict(lambda:{'2026-12-25':[0]*5,'2026-12-26':[0]*5})
    for r in R:
        k=keyf(r)
        for i in range(5): A[k][r[0]][i]+=r[-5+i]
    T={d:[sum(A[k][d][i] for k in A) for i in range(5)] for d in ('2026-12-25','2026-12-26')}
    o.append('■ '+title+'（広告費の割合 12/25→12/26｜1人呼ぶ値段｜カート÷クリック｜購入÷クリック）')
    for k in sorted(A,key=lambda k:-A[k]['2026-12-25'][0]):
        a,b=A[k]['2026-12-25'],A[k]['2026-12-26']
        f=lambda x:(f"{x[0]/x[2]:.0f}円" if x[2] else '—', f"{x[3]/x[2]:.1%}" if x[2] else '—', f"{x[4]/x[2]:.1%}" if x[2] else '—')
        fa,fb=f(a),f(b)
        o.append(f"  {k}: {a[0]/T['2026-12-25'][0]:.0%}→{b[0]/T['2026-12-26'][0]:.0%}｜{fa[0]}→{fb[0]}｜{fa[1]}→{fb[1]}｜{fa[2]}→{fb[2]}（クリック {a[2]:.0f}→{b[2]:.0f}・購入 {a[4]:.0f}→{b[4]:.0f}）")
    a,b=T['2026-12-25'],T['2026-12-26']
    o.append(f"  合計: 広告費 {a[0]:.0f}→{b[0]:.0f}・クリック {a[2]:.0f}→{b[2]:.0f}・カート÷クリック {a[3]/a[2]:.1%}→{b[3]/b[2]:.1%}・購入÷クリック {a[4]/a[2]:.2%}→{b[4]/b[2]:.2%}")
    # 顔ぶれの分: 12/26 のクリックの割合に 12/25 の区分ごとの割合を当てる
    for i,nm in ((3,'カート'),(4,'購入')):
        exp=sum((A[k]['2026-12-26'][2])*(A[k]['2026-12-25'][i]/A[k]['2026-12-25'][2] if A[k]['2026-12-25'][2] else 0) for k in A)
        base=a[i]/a[2]*b[2]
        o.append(f"  {nm}: 12/25 の割合のままなら {base:.1f}件 → 配り先の顔ぶれだけ 12/26 にすると {exp:.1f}件（顔ぶれの分 ×{exp/base:.2f}）→ 実際 {b[i]:.0f}件（同じ先の中の分 ×{b[i]/exp:.2f}）")
    o.append('')
P=rows('place_1225_1226_raw.json'); G=rows('agegender_1225_1226_raw.json')
block('配置',P,lambda r:r[1]+'/'+r[2])
block('年代×性別',G,lambda r:r[1]+'/'+r[2])
block('年代だけ（44歳以下／45歳以上）',G,lambda r:'44歳以下' if r[1] in('18-24','25-34','35-44') else '45歳以上')
open(D+'mix_2030.txt','w',encoding='utf-8').write('\n'.join(o)+'\n'); print('\n'.join(o))
