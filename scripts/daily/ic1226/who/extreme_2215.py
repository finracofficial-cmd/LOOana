# -*- coding: utf-8 -*-
"""12/26 22時台 ユーザー「3日にしようか。めっちゃ売れてない・めっちゃ売れてたら1日で変える感じがいい」
1日だけ飛び抜けて悪い／良い日のあと3日がどうなったかで「めっちゃ」の線を決める（11/08〜12/21 の朝・続いている10商品・12/24 の freq と同じ土台）"""
import io, contextlib
src=open('scripts/daily/ic1224/freq/freq_1224.py',encoding='utf-8').read().split("out.append('# ③")[0].split("# ③ 予算を動かした回数")[0]
# w1223 の「12/23 の暫定の広告費と一致」の確認だけ外す（daily_ad.csv は確定値 123,553 に直してある）
a="exec(open('scripts/daily/w1223.py', encoding='utf-8').read(), g)"; assert src.count(a)==1
src=src.replace(a,"exec('\\n'.join(l for l in open('scripts/daily/w1223.py', encoding='utf-8').read().split('\\n') if '広告費 照合' not in l), g)")
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(src,g)
R,days,rows=g['R'],g['days'],g['rows']; assert len(rows)==316
out=['条件（前日の倍率・7日の倍率）｜のべ日数・商品｜そのあと3日の倍率（合計）｜1.25以上｜1.0未満']
def grp(lab,f):
    v=[(n,d,y) for n,d,y,p in rows if f(p)]
    if not v: out.append(lab+'｜なし'); return
    t=[0,0]
    for n,d,y in v:
        j=days.index(d); t[0]+=sum(R[n][x][0] for x in days[j:j+3]); t[1]+=sum(R[n][x][1] for x in days[j:j+3])
    out.append(f"{lab}｜{len(v)}日・{len({x[0] for x in v})}商品｜{t[0]/t[1]:.2f}｜{sum(x[2]>=1.25 for x in v)}｜{sum(x[2]<1 for x in v)}")
grp('全部の日',lambda p:True)
for a in (.75,.5,.3): grp(f'前日 {a} 未満',lambda p:p[0]<a)
grp('前日 0.5 未満 かつ 7日 1.25 以上',lambda p:p[0]<.5 and p[4]>=1.25)
grp('前日 0.5 未満 かつ 7日 1.25 未満',lambda p:p[0]<.5 and p[4]<1.25)
grp('前日 0.75 未満 かつ 7日 1.25 未満',lambda p:p[0]<.75 and p[4]<1.25)
grp('前日 1.0 未満 かつ 7日 1.0 未満',lambda p:p[0]<1 and p[4]<1)
for a in (2,2.5,3): grp(f'前日 {a} 以上',lambda p:p[0]>=a)
grp('前日 2.5 以上 かつ 7日 1.5 以上',lambda p:p[0]>=2.5 and p[4]>=1.5)
grp('前日 2.0 以上 かつ 7日 1.5 以上',lambda p:p[0]>=2 and p[4]>=1.5)
grp('前日 2.0 以上 かつ 7日 1.5 未満',lambda p:p[0]>=2 and p[4]<1.5)
grp('前日 1.5〜2.0 かつ 7日 1.5 以上',lambda p:1.5<=p[0]<2 and p[4]>=1.5)
open('scripts/daily/ic1226/who/extreme_2215.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
