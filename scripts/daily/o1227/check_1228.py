# -*- coding: utf-8 -*-
"""MUSE の4日・7日の検算（Meta の購入額×商品の粗利率÷広告費）と、動かしたあとの2日・3日"""
import io,contextlib,json,csv
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/o1227/quick_1228.py').read(),g)
out=[]; p=lambda *a:(out.append(' '.join(map(str,a))),print(*a))
mg={}
for t in {t for _,t in g['Q']}:
    x=[sum(g['Q'][D,t][j] for D in g['DS'] if (D,t) in g['Q']) for j in (1,2)]; mg[t]=x[1]/x[0]
def val(f):
    r={}
    for l in json.load(open('scripts/daily/o1227/'+f))['data']['data'].splitlines()[1:]:
        if l.strip(): a=next(csv.reader([l.strip()])); r[a[0]]=(float(a[1]),0 if a[2]=='null' else float(a[2]))
    return r
v4,v7=val('meta_adset_1224_1227_raw.json'),val('meta_adset_1221_1227_raw.json')
MU={'カタログ全部（テスト）':(1.94,1.61),'クリップ式ソーラーセンサーライト':(2.35,1.96),'ソーラー充電式トランクセンサーライト':(1.21,1.39),'4-in-1マルチクリーナー':(1.59,1.88),'ナノガラス脱毛パッド２冬テスト':(1.15,1.55),'ナノガラス脱毛パッド２':(1.27,1.24),'W固定スマホ車載ホルダー -sab':(1.45,1.13),'W固定スマホ車載ホルダー':(1.68,1.74),'伸縮ガラスクリーナー sabu':(.98,.89),'クリアビューレインガードフィルムv2 - コピー':(.98,1.19),'ワイド水切りワイパー':(1.27,1.13),'油膜除去＆撥水ガラスクリーナー':(1.55,1.67)}
cm=g['agg']('CAT',g['W']['7日'])[1]; cr=cm[2]/cm[1]
p('■ Meta の購入額で計算し直した 4日・7日 ↔ MUSE')
for k,(a,b) in MU.items():
    t=next((x for x in mg if x in k or k.startswith(x)),None); m=cr if 'カタログ' in k else mg[t]
    x,y=v4[k],v7[k]; p(k,f"粗利率{m:.2f} 4日 {x[1]*m/x[0]:.2f}（MUSE {a}） 7日 {y[1]*m/y[0]:.2f}（MUSE {b}） ROAS {x[1]/x[0]:.2f}/{y[1]/y[0]:.2f}")
g['W'].update({'26-27':g['DS'][5:],'25-27':g['DS'][4:],'21-24':g['DS'][:4]})
p('■ 動かしたあと（商品全体）')
for t in ('クリップ式ソーラーセンサーライト','油膜除去＆撥水ガラスクリーナー','4-in-1マルチクリーナー','ワイド水切りワイパー','ソーラー充電式トランクセンサーライト','W固定スマホ車載ホルダー','ナノガラス脱毛パッド'):
    o=[]
    for w in ('21-24','25-27','26-27'):
        x,a=g['pr'](t,w); o.append(f"{w} {x[0]:.0f}個 {x[2]/a if a else 0:.2f} {x[2]-a:+.0f}")
    p(t,'｜',' ｜ '.join(o))
for w in ('21-24','25-27','26-27'):
    m,t,z=g['agg']('CAT',g['W'][w]); p('カタログ',w,f"ROAS {t[1]/m[0]:.2f} 倍率 {t[2]/m[0]:.2f} {t[2]-m[0]:+.0f} 広{m[0]:.0f}")
open('scripts/daily/o1227/check_1228.txt','w').write('\n'.join(out)+'\n')
