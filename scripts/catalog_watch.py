"""カタログ全部（テスト）が、売れないページに人を送っていないかを見る（2026-12-24 ユーザー「今後カタログで送客して全然売れねーやつ来たらおしえて」）
使い方: python3 scripts/catalog_watch.py <raw.json> [保存先]
取得: { p14: shopifyqlQuery(query:"FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout WHERE utm_campaign = '6966272711008' GROUP BY landing_page_path SINCE <14日前> UNTIL <昨日> ORDER BY sessions DESC LIMIT 20"){parseErrors tableData{rows}} t14: 同じ文で GROUP BY なし }
raw.json: graphql の結果。p14（着いたページ別 sessions・カート・購入・直近14日・utm_campaign 6966272711008）と t14（合計）を別名で入れる
線: 14日で来た人に対して、買った人が「ほかのページの割合」からの見込みより少なく、その少なさが偶然で起きる確率が 5% 以下（目安 110人で0件・175人で1件以下・235人で2件以下・300人で3件以下）
外すのはユーザー（Shopify の商品の「公開」で Facebook & Instagram をオフ）。すでに外したものは OFF に足す"""
import json,sys,math
NAME={'thickened-magic-cleaning-cloth':'クリア仕上げガラスクロス','outdoor-warming-heated-blanket':'3WAY着る電気ブランケット','trapezius-neck':'ネックマッサージャー','silicone-magnetic-door-lock':'マグネットドアクッション','nano-fine-fiber':'伸縮ガラスクリーナー','vacuum-adsorption-car':'W固定スマホ車載ホルダー','vehicle-mounted-storage':'高見えレザードアポケット','reciprocating-shaver':'携帯電動シェーバー','car-phone-holder':'360°マルチクリップ車載スマホホルダー','hotel-toilet':'壁掛けディスペンサー','washable-reusable':'ナノガラス脱毛パッド','car-wiper-hole':'ワイパーリフレッシュツール','soft-silicone-car-squeegee':'ワイド水切りワイパー','portable-small-wireless':'4-in-1マルチクリーナー','car-day-and-night':'2WAY防眩サンバイザー','waterproof-film':'クリアビューレインガードフィルム','car-multifunction-storage':'ドアサイド収納ボックス','thickened-toka':'ふわとろ高密度ブランケット'}
OFF={'クリア仕上げガラスクロス','3WAY着る電気ブランケット'}   # 12/24 18:58・19:06 にユーザーが Facebook & Instagram から外した
le=lambda k,m:sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
d=json.load(open(sys.argv[1])); d=d.get('data',d); R=lambda k:d[k]['tableData']['rows']
g=lambda r:(int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout']))
P=[]
for r in R('p14'):
    h=r['landing_page_path'].split('/')[-1]; P.append((next((v for k,v in NAME.items() if h.startswith(k)),h[:40]),)+g(r))
t=g(R('t14')[0]); bad=set()
for _ in range(5):                       # 当たったページを除いた割合で見込みを出し直す
    s=[t[0]-sum(p[1] for p in P if p[0] in bad),t[2]-sum(p[3] for p in P if p[0] in bad)]; rate=s[1]/s[0]
    new={p[0] for p in P if p[1]*rate>p[3] and le(p[3],p[1]*rate)<=.05}
    if new<=bad: break
    bad|=new
out=[f'カタログ全部（テスト）14日: 来た人{t[0]}・買った{t[2]}（{t[2]/t[0]:.2%}）｜当たったページを除くと {rate:.2%}']
for n,a,c,b in P:
    e=a*rate; q=le(b,e); out.append(f"{'外した' if n in OFF else '★知らせる' if n in bad else '　'} {n}: {a}人・カート{c}・買った{b}（{b/a:.1%}）｜見込み{e:.1f}・この数以下{q:.0%}")
x='\n'.join(out); print(x)
if len(sys.argv)>2: open(sys.argv[2],'w').write(x+'\n')
