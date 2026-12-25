"""カタログ全部（テスト）が、売れないページに人を送っていないかを見る（2026-12-24 ユーザー「今後カタログで送客して全然売れねーやつ来たらおしえて」）
（12/25〜 外す・残すはここの人数ではなく scripts/catalog_money.py の広告費と粗利で決める。★は「人は多いが買われていない」の印だけ）
使い方: python3 scripts/catalog_watch.py <raw.json> [保存先]
取得: { p14: shopifyqlQuery(query:"FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout WHERE utm_campaign = '6966272711008' GROUP BY landing_page_path SINCE <14日前> UNTIL <昨日> ORDER BY sessions DESC LIMIT 20"){parseErrors tableData{rows}} t14: 同じ文で GROUP BY なし・p30／t30: 30日前から（p30 は AND landing_page_path CONTAINS '/products/'・LIMIT 35）}
raw.json: graphql の結果。p14（着いたページ別 sessions・カート・購入・直近14日・utm_campaign 6966272711008）と t14（合計）を別名で入れる
線: 14日で来た人に対して、買った人が「ほかのページの割合」からの見込みより少なく、その少なさが偶然で起きる確率が 5% 以下（目安 110人で0件・175人で1件以下・235人で2件以下・300人で3件以下）
外すのはユーザー（Shopify の商品の「公開」で Facebook & Instagram をオフ）。すでに外したものは OFF に足す"""
import json,sys,math
NAME={'winter-windproof-and-cold':'裏起毛タッチ防寒グローブ','winter-sweatwear':'防風あったか裏起毛パンツ','smart-uv-light':'コードレスダブルミスト加湿器','dual-nozzle':'充電式ダブルミスト卓上加湿器','magnetic-anti-frost':'車用フロントガラス凍結防止カバー','heated-car-seat':'車用ヒートシートクッション','portable-mini-ice-pack':'4WAY 取り付けOK 小型瞬間冷却ハンディファン','sun-umbrella':'形状記憶日傘','uv-protective-long':'接触冷感UVパーカー','household-small-air':'卓上冷感クーラー','cotton-linen':'UVハット','handheld-fan-outdoor':'瞬間冷却ハンディファン','usb-rechargeable-silent':'3WAYサーキュレーター扇風機','womens-long-uv':'UVアームカバー','french-style':'湯上がりガーゼワンピース','portable-small-waist':'5WAY腰掛けファン','dry-beach':'瞬間冷感ポンチョ','car-wash-cotton':'伸縮ワックス洗車ブラシ','smart-toothbrush':'UV歯ブラシ除菌器','small-portable-mini-sealing':'ポータブルヒートシーラー','new-large-screen':'コードレス毛玉クリーナー','thickened-magic-cleaning-cloth':'クリア仕上げガラスクロス','outdoor-warming-heated-blanket':'3WAY着る電気ブランケット','trapezius-neck':'ネックマッサージャー','silicone-magnetic-door-lock':'マグネットドアクッション','nano-fine-fiber':'伸縮ガラスクリーナー','vacuum-adsorption-car':'W固定スマホ車載ホルダー','vehicle-mounted-storage':'高見えレザードアポケット','reciprocating-shaver':'携帯電動シェーバー','car-phone-holder':'360°マルチクリップ車載スマホホルダー','hotel-toilet':'壁掛けディスペンサー','washable-reusable':'ナノガラス脱毛パッド','car-wiper-hole':'ワイパーリフレッシュツール','soft-silicone-car-squeegee':'ワイド水切りワイパー','portable-small-wireless':'4-in-1マルチクリーナー','car-day-and-night':'2WAY防眩サンバイザー','waterproof-film':'クリアビューレインガードフィルム','car-multifunction-storage':'ドアサイド収納ボックス','thickened-toka':'ふわとろ高密度ブランケット'}
OFF={'クリア仕上げガラスクロス','3WAY着る電気ブランケット','ワイパーリフレッシュツール'}   # 12/24 18:58・19:06 にユーザーが Facebook & Instagram から外した
# 季節の商品。12/24 ユーザー「シーズンなのに売れないのはもう今後外す様にしようか」＝旬のあいだに★が出たら「外す」を勧める。旬でない時期は人が来ないので残す
SEASON={'3WAY着る電気ブランケット','ふわとろ高密度ブランケット','裏起毛タッチ防寒グローブ','防風あったか裏起毛パンツ','コードレスダブルミスト加湿器','充電式ダブルミスト卓上加湿器','車用フロントガラス凍結防止カバー','車用ヒートシートクッション','4WAY 取り付けOK 小型瞬間冷却ハンディファン','形状記憶日傘','接触冷感UVパーカー','卓上冷感クーラー','UVハット','瞬間冷却ハンディファン','3WAYサーキュレーター扇風機','UVアームカバー','湯上がりガーゼワンピース','5WAY腰掛けファン','瞬間冷感ポンチョ'}
le=lambda k,m:sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
g=lambda r:(int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout']))
d=json.load(open(sys.argv[1])); d=d.get('data',d); out=[]
for w in ('14','30'):                        # 14日と30日の両方で見る（来る人の少ない季節の商品は14日では線に届かない）
    if 'p'+w not in d: continue
    P=[]
    for r in d['p'+w]['tableData']['rows']:
        h=r['landing_page_path'].split('/')[-1]; P.append((next((v for k,v in NAME.items() if h.startswith(k)),h[:40]),)+g(r))
    t=g(d['t'+w]['tableData']['rows'][0]); bad=set()
    for _ in range(5):                       # 当たったページを除いた割合で見込みを出し直す
        s=[t[0]-sum(p[1] for p in P if p[0] in bad),t[2]-sum(p[3] for p in P if p[0] in bad)]; rate=s[1]/s[0]
        new={p[0] for p in P if p[1]*rate>p[3] and le(p[3],p[1]*rate)<=.05}
        if new<=bad: break
        bad|=new
    out.append(f'カタログ全部（テスト）{w}日: 来た人{t[0]}・買った{t[2]}（{t[2]/t[0]:.2%}）｜当たったページを除くと {rate:.2%}')
    for n,a,c,b in P:
        e=a*rate; q=le(b,e); out.append(f"{'外した' if n in OFF else '★知らせる' if n in bad else '　'}{'〔季節〕' if n in SEASON else ''} {n}: {a}人・カート{c}・買った{b}（{b/a:.1%}）｜見込み{e:.1f}・この数以下{q:.0%}")
x='\n'.join(out); print(x)
if len(sys.argv)>2: open(sys.argv[2],'w').write(x+'\n')
