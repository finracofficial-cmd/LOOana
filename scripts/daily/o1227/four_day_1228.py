# -*- coding: utf-8 -*-
"""MUSE と決めた「4日倍率」のルールを、11/08〜12/21 の朝・続いている10商品・のべ316日で確かめる（土台は extreme_2215 と同じ・商品全体の注文）"""
import io, contextlib
src=open('scripts/daily/ic1224/freq/freq_1224.py',encoding='utf-8').read().split("out.append('# ③")[0].split("# ③ 予算を動かした回数")[0]
a="exec(open('scripts/daily/w1223.py', encoding='utf-8').read(), g)"; assert src.count(a)==1
src=src.replace(a,"exec('\\n'.join(l for l in open('scripts/daily/w1223.py', encoding='utf-8').read().split('\\n') if '広告費 照合' not in l), g)")
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(src,g)
R,days,rows=g['R'],g['days'],g['rows']; assert len(rows)==316
def rt(n,ds): return sum(R[n][x][0] for x in ds)/sum(R[n][x][1] for x in ds)
D=[]
for n,d,y,p in rows:
    j=days.index(d); D.append((n,j,y,{w:rt(n,days[j-w:j]) for w in (1,3,4,7)},rt(n,days[j-2:j-1])))
out=['# 何日の倍率が、そのあと3日の倍率にいちばん近かったか（外れ幅の平均・小さいほど良い）']
out.append(' ｜ '.join(f"{w}日 {sum(abs(x[3][w]-x[2]) for x in D)/len(D):.2f}" for w in (1,3,4,7)))
out.append('# 条件に当たった朝のあと3日（合計の倍率）')
def grp(lab,f):
    v=[x for x in D if f(x)]
    if not v: out.append(lab+'｜なし'); return
    t=[sum(R[x[0]][z][k] for x in v for z in days[x[1]:x[1]+3]) for k in (0,1)]
    out.append(f"{lab}｜{len(v)}日・{len({x[0] for x in v})}商品｜{t[0]/t[1]:.2f}｜1.25以上 {sum(x[2]>=1.25 for x in v)}｜1.0未満 {sum(x[2]<1 for x in v)}")
grp('全部の日',lambda x:True)
grp('下げ（MUSE）2日続けて1.0未満 かつ 4日1.25未満',lambda x:x[3][1]<1 and x[4]<1 and x[3][4]<1.25)
grp('  うち 7日は1.25以上',lambda x:x[3][1]<1 and x[4]<1 and x[3][4]<1.25 and x[3][7]>=1.25)
grp('  うち 7日も1.25未満',lambda x:x[3][1]<1 and x[4]<1 and x[3][4]<1.25 and x[3][7]<1.25)
grp('4日1.25未満（1日の条件なし）',lambda x:x[3][4]<1.25)
grp('7日1.25未満（1日の条件なし）',lambda x:x[3][7]<1.25)
grp('上げ 4日1.5以上',lambda x:x[3][4]>=1.5)
grp('  うち 7日は1.5未満',lambda x:x[3][4]>=1.5 and x[3][7]<1.5)
grp('  うち 7日も1.5以上',lambda x:x[3][4]>=1.5 and x[3][7]>=1.5)
open('scripts/daily/o1227/four_day_1228.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
