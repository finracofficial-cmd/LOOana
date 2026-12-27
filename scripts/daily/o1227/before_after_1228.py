# -*- coding: utf-8 -*-
"""12/28: 毎日版（12/16〜12/26）↔ その前の2週間（12/02〜12/15）。保存済みファイルだけ"""
import datetime
s=open('scripts/daily/ic1223/cut2/worst_1223.py').read().split("D=sorted(")[0]
exec(s)
D=sorted(d for d in NET if '2026-11-15'<=d<='2026-12-27')
def show(lab,ds):
    ad=sum(AD[d] for d in ds); gp=sum(NET[d]-CO[d] for d in ds); c=sum(CL[d] for d in ds); im=sum(IM[d] for d in ds); n=len(ds)
    P(f"{lab}｜{n}日｜利益/日 {(gp-ad)/n:,.0f}｜倍率 {gp/ad:.2f}｜広告費/日 {ad/n:,.0f}｜1人呼ぶ値段 {ad/c:.0f}円（1000回 {1000*ad/im:,.0f}円・押す {c/im:.2%}）｜来た1人から残る粗利 {gp/c:.0f}円")
f=lambda a,b,ex=():[d for d in D if a<=d<=b and d not in ex]
show('11/18〜12/01',f('2026-11-18','2026-12-01'))
show('12/02〜12/15',f('2026-12-02','2026-12-15'))
show('  12/14（障害の日）を除く',f('2026-12-02','2026-12-15',('2026-12-14',)))
show('12/16〜12/26 毎日版',f('2026-12-16','2026-12-26'))
show('12/27 だけ',f('2026-12-27','2026-12-27'))
open('scripts/daily/o1227/before_after_1228.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
