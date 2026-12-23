# -*- coding: utf-8 -*-
"""12/23: 広告セットごとの「1人呼ぶ値段の上限」（倍率 1.25・1.5 になる値段）＝ 来た1人から残る粗利（12/09〜12/22・start_here と同じ作り）÷ 1.25／1.5。終日の数字だけ"""
import sys, io, contextlib
src=open('scripts/start_here.py',encoding='utf-8').read()
sys.argv=['x','2026-12-22','/dev/null']; src=src.replace("__file__.rsplit('/scripts/', 1)[0] + '/'","'/home/user/LOOana/'")
i=src.index("byp = collections.defaultdict(list)")
ns={}
with contextlib.redirect_stdout(io.StringIO()): exec(src,ns)
out=[]; P=out.append
P('広告セット｜14日: 倍率・1人呼ぶ値段・来た1人から残る粗利｜上限 1.25・1.5｜7日: 倍率・1人呼ぶ値段・CTR・来た100人の注文（印つき）｜注文14日')
rows=[]
for (p,k),x in ns['CURS'].items():
    w=ns['W7'][(p,k)]
    if not x['clk'] or not w['clk']: continue
    rows.append((x['gpc']/(x['cost']/x['clk']),k[1],x,w))
for r,n,x,w in sorted(rows,key=lambda q:-q[0]):
    P(f"  {n}｜{r:.2f}・{x['cost']/x['clk']:.0f}円・{x['gpc']:.0f}円｜{x['gpc']/1.25:.0f}円・{x['gpc']/1.5:.0f}円｜{w['gpc']/(w['cost']/w['clk']):.2f}・{w['cost']/w['clk']:.0f}円・{w['clk']/w['imp']:.2%}・{100*w['o']/w['clk']:.1f}件｜{x['o']}")
open('scripts/daily/ic1223/bench/limit_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
