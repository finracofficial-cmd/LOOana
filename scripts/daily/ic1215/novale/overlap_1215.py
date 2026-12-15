# -*- coding: utf-8 -*-
"""novale.jp と LOOTY の商品の重なり。同じ物かは、題名の言葉の組み合わせで Claude が対応づけた（下の PAIRS）。
使い方: python3 -I overlap_1215.py <novale products_p1.json> <looty_products_1215_raw.json> <out.txt>
"""
import json, sys, datetime, statistics as st
N = json.load(open(sys.argv[1], encoding='utf-8'))['products']
L = json.load(open(sys.argv[2], encoding='utf-8'))['data']['products']['nodes']
# (novale の handle, LOOTY の題名に含まれる言葉) ＝ Claude が題名から対応づけたもの
PAIRS = [
 ('electric-ice-scraper', None), ('anti-glare-2way-sun-visor', '2WAY防眩サンバイザー'), ('golf-grip-trainer', '右打ち用グリップトレーナー'),
 ('clip-phone-holder', '360°マルチクリップ車載スマホホルダー'), ('ems-nose-care', 'スマートノーズEMS美顔器'),
 ('rain-guard-film', 'クリアビューレインガードフィルム'), ('wide-silicone-squeegee', 'ワイド水切りワイパー'),
 ('wearable-elec', '3WAY着る電気ブランケット'), ('windproof-fleece-pants', '防風あったか裏起毛パンツ'),
 ('winter-touch-gloves', '裏起毛タッチ防寒グローブ'), ('ultralight-folding-chair', None),
 ('car-wax-brush', '伸縮ワックス洗車ブラシ'), ('door-cushion', 'マグネットドアクッション'), ('heat-sealer', 'ポータブルヒートシーラー'),
 ('cordless-humidifier', 'コードレスダブルミスト加湿器'), ('leather-headrest-hook', '高見えレザーヘッドレストフック'),
 ('facial-wand', '温感EMSフェイシャルワンド'), ('foot-brush', '3D足臭リセットブラシ'), ('folding-stool', '1秒折り畳みチェア'),
 ('2way-seat-box', '2WAYシートボックス'), ('photochromic-sunglasses', '偏光・調光サングラス'), ('gua-sha', 'むくみ取りかっさ'),
 ('windshield-cleaner', 'LOOTY伸縮ガラスクリーナー'), ('magic-insole', '快適マジックインソール'),
 ('car-phone-holder', 'W固定スマホ車載ホルダー'), ('portable-shaver', '携帯電動シェーバー'), ('waist-fan', '5WAY腰掛けファン'),
 ('tabletop-mini-cooler', '卓上冷感クーラー'), ('uv-arm-cover', '接触冷感UVアームカバー'), ('ultrasonic-mushiyoke-blocker', '害虫ブロッカー'),
 ('cool-poncho', '瞬間冷感ポンチョ'), ('3way-circulator', '3WAYサーキュレーター扇風機'), ('posture-chair', '姿勢サポートチェア'),
 ('health-sandal', 'LOOTY健康サンダル'), ('uv-cut-parka', 'LOOTY接触冷感UVパーカー'), ('carabiner-sun-umbrella', '完全遮光・形状記憶・晴雨兼用・UV日傘'),
 ('uv-sun-umbrella', 'LOOTY 形状記憶日傘'), ('nano-bubble-shower', 'LOOTYナノバブルシャワーヘッド'), ('uv-toothbrush', 'UV歯ブラシ除菌器'),
 ('soap-dispenser', 'LOOTY壁掛けディスペンサー'), ('balance-slipper', 'LOOTYバランスケアスリッパ'), ('nano-glass-hair-pad', 'ナノガラス脱毛パッド'),
 ('handy-fan-clip', '4WAY 取り付けOK 小型瞬間冷却ハンディファン'), ('style-up-insole', None), ('glass-oil-film-cleaner', None), ('led-jump-ball', None), ('passenger-seat-cushion', None), ('冷却ハンディファン', 'LOOTY 瞬間冷却ハンディファン'),
]
def nfind(key):
    c = [p for p in N if p['handle'].startswith(key)]
    return c[0] if c else None
def lfind(word):
    c = [p for p in L if word in p['title'] and p['status'] in ('ACTIVE',) and p['publishedAt']]
    c.sort(key=lambda p: p['publishedAt'])
    return c[0] if c else None
D = lambda s: datetime.date.fromisoformat(s[:10])
out, lags, used = [], [], set()
out.append("novale の公開日｜novale の題名（短く）｜novale 値段｜LOOTY の公開日｜LOOTY 値段｜差（日・novale − LOOTY）")
for nk, lw in PAIRS:
    n = nfind(nk)
    if not n: out.append(f"（novale に {nk} が見つからない）"); continue
    used.add(n['handle'])
    np_ = min(float(v['price']) for v in n['variants'])
    l = lfind(lw) if lw else None
    if l:
        lag = (D(n['published_at']) - D(l['publishedAt'])).days; lags.append(lag)
        out.append(f"{n['published_at'][:10]}｜{n['title'][9:40]}｜{np_:,.0f}｜{l['publishedAt'][:10]}｜{float(l['priceRangeV2']['minVariantPrice']['amount']):,.0f}｜{lag:+d}")
    else:
        out.append(f"{n['published_at'][:10]}｜{n['title'][9:40]}｜{np_:,.0f}｜（LOOTY に無い）")
rest = [p for p in N if p['handle'] not in used]
out.append(f"\n対応づけなかった novale の商品 {len(rest)}本: " + '・'.join(p['title'].replace('【本日セール終了⏰】','')[:22] for p in rest))
out.append(f"\nLOOTY と同じ商品 {len(lags)}本 / novale {len(N)}本。公開日の差（novale − LOOTY）: 中央値 {st.median(lags):+.0f}日・LOOTY より後 {sum(1 for x in lags if x>0)}本・同じ日 {sum(1 for x in lags if x==0)}本・前 {sum(1 for x in lags if x<0)}本")
open(sys.argv[3], 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
