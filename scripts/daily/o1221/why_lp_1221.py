# 12/22 ユーザー「昨日悪かったのは何が原因？」: 12/21 の着いたページごとのカート・購入を 12/14〜12/20 の割合と比べる
# 使い方: python3 -I why_lp_1221.py lp_1221_raw.json lp_1214_1220_raw.json
import json, math, sys
def pcdf(k,m): return sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
A=json.load(open(sys.argv[1])); B=json.load(open(sys.argv[2]))
def tab(d):
    cols=[c["name"] for c in d["columns"]]
    d={"rows":[dict(zip(cols,r)) if isinstance(r,list) else r for r in d["rows"]]}
    return {r['landing_page_path']:[int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_reached_checkout']),int(r['sessions_that_completed_checkout'])] for r in d['rows']}
a,b=tab(A),tab(B)
tot=[0,0,0,0]; ec_t=eo_t=0
for p,v in sorted(a.items(), key=lambda x:-x[1][0]):
    if p not in b or v[0]<20: continue
    w=b[p]; rc=w[1]/w[0]; ro=w[3]/w[0]; ec=v[0]*rc; eo=v[0]*ro; ec_t+=ec; eo_t+=eo
    for i in range(4): tot[i]+=v[i]
    pc=pcdf(v[1],ec) if v[1]<ec else 1-pcdf(v[1]-1,ec)
    po=pcdf(v[3],eo) if v[3]<eo else 1-pcdf(v[3]-1,eo)
    print(f"{p[:58]}｜来訪 {v[0]}｜カート {v[1]}（{v[1]/v[0]:.1%}｜前7日 {rc:.1%}・見込み {ec:.1f}・{'以下' if v[1]<ec else '以上'} {pc:.0%}）｜決済 {v[2]}｜購入 {v[3]}（見込み {eo:.1f}・{po:.0%}）")
print('合計', tot, f'カート見込み {ec_t:.1f}（以下 {pcdf(tot[1],ec_t):.1%}）・購入見込み {eo_t:.1f}（以下 {pcdf(tot[3],eo_t):.1%}）')
