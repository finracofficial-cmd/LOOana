# -*- coding: utf-8 -*-
"""12/24 00:5x ユーザー「色々広告いじったわ。その上で最適な広告毎の打ち手も教えて」: 配信中の広告16本を 12/23・7日・14日・出してから で。
倍率は印つきの注文 × 商品の7日の粗利率で置いた目安（ad_1224.py と同じ数え方）。上限＝来た1人から残る粗利 ÷1.25（limit_1224.txt・商品全部の注文）"""
import re, io, contextlib
src=open('scripts/daily/o1223/ad_1224.py',encoding='utf-8').read()
src=src[:src.index("out = ['# '")]
g={'__file__':'scripts/daily/o1223/ad_1224.py','__doc__':'x'}
exec(compile(src,'ad','exec'),g)
import datetime
ds=lambda n:[(datetime.date(2026,12,23)-datetime.timedelta(i)).isoformat() for i in range(n)]
OFF={'52593667485212','52585526941412','52585638480212'}
out=[]
for a in sorted((a for a in g['A'] if g['A'][a].get('2026-12-23',[0])[0]>0),key=lambda a:g['INFO'][a]):
    cp,s,ad=g['INFO'][a]
    out.append(f"■ {s}｜{ad}{'（今日止めた）' if a in OFF else ''}｜出した日 {g['FIRST'][a]}")
    for lab,D in (('昨日',ds(1)),('3日',ds(3)),('7日',ds(7)),('14日',ds(14)),('通算',sorted(g['A'][a]) if g['FIRST'][a]>'2026-11-20' else None)):
        if D is None: continue
        t,o=g['agg'](a,D); c,im,k,v,_=t
        if not c or not k: continue
        gm=g['GM'].get(g['prod'](cp),.74); r=o[1]*gm/c
        out.append(f"  {lab}: {c:,.0f}円・CPM {c/im*1000:,.0f}・CTR {k/im:.1%}・3秒 {v/im:.0%}・見た人が押す {k/v if v else 0:.1%}・1人 {c/k:.0f}円・{k}人→{o[0]}件（CVR {o[0]/k:.1%}）・倍率 {r:.2f}・利益 {o[1]*gm-c:+,.0f}")
open('scripts/daily/ic1224/moves/next_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
