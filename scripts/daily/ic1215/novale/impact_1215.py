# -*- coding: utf-8 -*-
"""novale.jp が LOOTY と同じ商品を出した前後で、LOOTY のその商品の広告の数字が変わったか（前14日 ↔ 後14日）。
同じ時期の LOOTY のほかの広告（対照）の変化で割って、時期の動きを除く。
novale の「公開日」を出した日とみなす（広告を出したか・いつ出したかは分からない）。
使い方: python3 -I impact_1215.py <novale products_p1.json> <out.txt>
"""
import csv, json, sys, datetime, collections, math, statistics as st
R = '/home/user/LOOana/'
N = {p['handle']: p for p in json.load(open(sys.argv[1], encoding='utf-8'))['products']}
# (novale の handle, LOOTY のキャンペーン名の頭, LOOTY の売上の商品名) ＝ Claude が題名から対応づけたもの
ITEMS = [('nano-glass-hair-pad', 'ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('posture-chair', '姿勢サポートチェア', '姿勢サポートチェア'),
 ('health-sandal', '健康サンダル', '健康サンダル'), ('uv-cut-parka', '接触冷感UVパーカー', '接触冷感UVパーカー'),
 ('carabiner-sun-umbrella', '完全遮光・形状記憶', '完全遮光・形状記憶'), ('uv-sun-umbrella', '形状記憶日傘', '形状記憶日傘'),
 ('nano-bubble-shower', 'ナノバブルシャワーヘッド', 'ナノバブルシャワーヘッド'), ('uv-toothbrush', 'UV歯ブラシ除菌器', 'UV歯ブラシ除菌器'),
 ('soap-dispenser', 'ディスペンサー', '壁掛けディスペンサー'), ('balance-slipper', 'バランスケアスリッパ', 'バランスケアスリッパ'),
 ('handy-fan-clip', '4WAY', '4WAY'), ('3way-circulator', '3WAYサーキュレーター', '3WAYサーキュレーター'),
 ('uv-arm-cover', '接触冷感UVアームカバー', '接触冷感UVアームカバー'), ('cool-poncho', '瞬間冷感ポンチョ', '瞬間冷感ポンチョ'),
 ('tabletop-mini-cooler', '卓上冷感クーラー', '卓上冷感クーラー'), ('ultrasonic-mushiyoke-blocker', '害虫ブロッカー', '害虫ブロッカー'),
 ('waist-fan', '5WAY腰掛けファン', '5WAY腰掛けファン'), ('car-phone-holder', 'W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'),
 ('portable-shaver', '携帯電動シェーバー', '携帯電動シェーバー'), ('magic-insole', '快適マジックインソール', '快適マジックインソール'),
 ('windshield-cleaner', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('2way-seat-box', '2WAYシートボックス', '2WAYシートボックス'),
 ('photochromic-sunglasses', '偏光・調光サングラス', '偏光・調光サングラス'), ('gua-sha', 'むくみ取りかっさ', 'むくみ取りかっさ'),
 ('leather-headrest-hook', '高見えレザーヘッドレストフック', '高見えレザーヘッドレストフック'), ('car-wax-brush', '伸縮ワックス洗車ブラシ', '伸縮ワックス洗車ブラシ'),
 ('door-cushion', 'マグネットドアクッション', 'マグネットドアクッション'), ('heat-sealer', 'ポータブルヒートシーラー', 'ポータブルヒートシーラー'),
 ('cordless-humidifier', 'コードレスダブルミスト加湿器', 'コードレスダブルミスト加湿器'), ('ems-nose-care', 'スマートノーズEMS美顔器', 'スマートノーズEMS美顔器'),
 ('rain-guard-film', 'クリアビューレインガードフィルム', 'クリアビューレインガードフィルム'), ('wide-silicone-squeegee', 'ワイド水切りワイパー', 'ワイド水切りワイパー'),
 ('clip-phone-holder', '360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'),
 ('anti-glare-2way-sun-visor', '2WAY防眩サンバイザー', '2WAY防眩サンバイザー')]
D = lambda s: datetime.date.fromisoformat(s[:10])
AD = collections.defaultdict(lambda: [0.0, 0, 0])     # (date, campaign) -> cost, imp, clicks
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    a = AD[(r['date'], r['campaign'])]; a[0] += float(r['cost']); a[1] += int(float(r['imp'])); a[2] += int(float(r['link_clicks']))
SA = collections.defaultdict(float)                     # (date, name) -> 売上（値引後）
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv', encoding='utf-8')):
    SA[(r['date'], r['name'])] += float(r['gross']) - float(r['disc'])
LAST = max(d for d, _ in AD)
launch = {h: D(N[h]['published_at']) for h, _, _ in ITEMS}
def camp_of(prefix, c): return c.startswith(prefix) and not c.startswith('カタログ')
def agg(days, pred_c, names):
    cost = imp = clk = 0; sale = 0.0
    for (d, c), v in AD.items():
        if d in days and pred_c(c): cost += v[0]; imp += v[1]; clk += v[2]
    for (d, n), v in SA.items():
        if d in days and n in names: sale += v
    return cost, imp, clk, sale
out = ["novale の公開日｜商品｜LOOTY 前14日 → 後14日（広告費・1人呼ぶ値段・クリック率・1,000回見せる値段・売上÷広告費）｜対照で割った比（後÷前）"]
res = []
for h, pre, sname in ITEMS:
    L0 = launch[h]
    bef = {(L0 - datetime.timedelta(days=i)).isoformat() for i in range(1, 15)}
    aft = {(L0 + datetime.timedelta(days=i)).isoformat() for i in range(0, 14) if (L0 + datetime.timedelta(days=i)).isoformat() <= LAST}
    if len(aft) < 7: out.append(f"{L0}｜{sname}｜後の日数が {len(aft)}日だけ＝比べない"); continue
    # 対照: この商品と、前後14日の間に novale が出したほかの同じ商品を除く
    excl = [p for (hh, p, _) in ITEMS if abs((launch[hh] - L0).days) <= 14]
    ctrl = lambda c: not c.startswith('カタログ') and not any(c.startswith(p) for p in excl)
    ctrl_names = {n for (_, n) in SA} - {s for (hh, _, s) in ITEMS if abs((launch[hh] - L0).days) <= 14}
    pb = agg(bef, lambda c: camp_of(pre, c), {sname}); pa = agg(aft, lambda c: camp_of(pre, c), {sname})
    cb = agg(bef, ctrl, ctrl_names); ca = agg(aft, ctrl, ctrl_names)
    if pb[2] < 200 or pa[2] < 200 or pb[0] < 30000 or pa[0] < 30000:
        out.append(f"{L0}｜{sname}｜LOOTY の広告が少ない（前 {pb[0]:,.0f}円・{pb[2]}クリック／後 {pa[0]:,.0f}円・{pa[2]}クリック）＝比べない"); continue
    m = lambda x: dict(cpc=x[0] / x[2], ctr=x[2] / x[1], cpm=x[0] / x[1] * 1000, roas=x[3] / x[0])
    P0, P1, C0, C1 = m(pb), m(pa), m(cb), m(ca)
    rr = {k: (P1[k] / P0[k]) / (C1[k] / C0[k]) for k in P0}
    # 1人呼ぶ値段の比のぶれ（クリック数からの ±2σ・対数）
    se = 2 * math.sqrt(1 / pb[2] + 1 / pa[2])
    res.append((sname, L0, rr, se, pb, pa))
    out.append(f"{L0}｜{sname}｜{pb[0]:,.0f} → {pa[0]:,.0f}円・{P0['cpc']:.0f} → {P1['cpc']:.0f}円・{P0['ctr']:.2%} → {P1['ctr']:.2%}・{P0['cpm']:,.0f} → {P1['cpm']:,.0f}・{P0['roas']:.2f} → {P1['roas']:.2f}"
               f"｜対照で割って 1人呼ぶ値段 ×{rr['cpc']:.2f}（ぶれ ×{math.exp(-se):.2f}〜{math.exp(se):.2f}）・クリック率 ×{rr['ctr']:.2f}・見せる値段 ×{rr['cpm']:.2f}・売上÷広告費 ×{rr['roas']:.2f}")
out.append('')
if res:
    for k, lab in [('cpc', '1人呼ぶ値段'), ('ctr', 'クリック率'), ('cpm', '1,000回見せる値段'), ('roas', '売上÷広告費')]:
        v = [r[2][k] for r in res]
        worse = sum(1 for x in v if (x > 1 if k in ('cpc', 'cpm') else x < 1))
        out.append(f"{lab}: 比べた {len(v)}商品の真ん中 ×{st.median(v):.2f}（悪くなった向き {worse}本・幾何平均 ×{math.exp(st.mean(math.log(x) for x in v)):.2f}）")
    sig = [r for r in res if abs(math.log(r[2]['cpc'])) > r[3]]
    out.append("1人呼ぶ値段がクリック数のぶれの外まで動いた商品: " + ('・'.join(f"{r[0]} ×{r[2]['cpc']:.2f}" for r in sig) or 'なし'))
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
