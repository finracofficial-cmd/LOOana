# 12/19 11時台 ユーザー「パフォーマンスの悪い広告、特に今日とか昨日一昨日で改善しなきゃ行けないことを明記して」
# 広告セットごとに 12/17・12/18（終日）・12/19（0時〜11時台の途中）と、比べる元（12/03〜12/16）を並べる。
# Meta: meta_ad_1217_1219_raw.json（広告×日）／比べる元の Meta は data/daily/daily_ad_video.csv
# Shopify: shop_1217_1219_raw.json の s（広告から来た来訪×日×広告ID）・b（比べる元 12/03〜12/16）
# 商品の倍率（12/17・12/18）は o1217/prod_profit_1217.txt・o1218/prod_profit_1218.txt の値を写した（検算済みの表）
import json, csv, collections, math
M = json.load(open('meta_ad_1217_1219_raw.json'))['data']['data'].splitlines()[1:]
S = json.load(open('shop_1217_1219_raw.json'))['data']
DAYS = ['2026-12-17', '2026-12-18', '2026-12-19']
# 広告セット: (表示名, Meta の広告セット名の条件, 来訪の印 [(utm_campaign, utm_content)])
AS = [
 ('伸縮ガラスクリーナー（主）', ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), [('52565416390612','52565416390412'),('52565416390612','52590122221812')]),
 ('伸縮ガラスクリーナー sabu', ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'), [('52565416390612','52574893796212')]),
 ('伸縮ガラスクリーナー sabu 3', ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu 3'), [('52565416390612','52593676978812')]),
 ('ナノガラス脱毛パッド２', ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド２'), [('6982162094208','6982375685008')]),
 ('ナノガラス脱毛パッド２冬テスト', ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド２冬テスト'), [('6982162094208','52591064841012')]),
 ('スマートノーズEMS美顔器 v2', ('スマートノーズEMS美顔器v2', 'スマートノーズEMS美顔器v2'), [('52585638480412','52585778170012'),('52585638480412','52585638480212')]),
 ('4-in-1マルチクリーナー', ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), [('52564932932612','52573510000212')]),
 ('W固定スマホ車載ホルダー（主）', ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), [('52550574686812','52575817432012'),('52550574686812','52575817434812')]),
 ('W固定スマホ車載ホルダー -sab', ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー -sab'), [('52550574686812','52576417698612')]),
 ('ワイド水切りワイパー', ('ワイド水切りワイパー', 'ワイド水切りワイパー'), [('52583270619412','52583270619612'),('52583270619412','52585526941412')]),
 ('快適マジックインソール v4-2', ('快適マジックインソール v4', '快適マジックインソール v4-2'), [('52592440552412','52592594340212'),('52592440552412','52593663466412')]),
 ('高見えレザードアポケット v2', ('高見えレザードアポケットv2', '高見えレザードアポケットv2'), [('52592748435012','52592748447212'),('52592748435012','52593667485212')]),
 ('クリアビューレインガードフィルム v2（12/18 で停止）', ('クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルムv2'), [('52587769765412','52587770019812'),('52587769765412','52590113642212')]),
 ('クリアビューレインガードフィルム v2 - コピー', ('クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルムv2 - コピー'), [('52587769765412','52593672799012')]),
 ('ポータブルヒートシーラー v3', ('ポータブルヒートシーラーv3', 'ポータブルヒートシーラーv3'), [('52593388009812','52593388039812')]),
 ('油膜除去＆撥水ガラスクリーナー', ('油膜除去＆撥水ガラスクリーナー', '油膜除去＆撥水ガラスクリーナー'), [('52593610180412','52593610209012')]),
 ('ソーラー充電式トランクセンサーライト', ('ソーラー充電式トランクセンサーライト', 'ソーラー充電式トランクセンサーライト'), [('52593614043412','52593614127212')]),
 ('カタログ全部（テスト）', ('カタログ全部（テスト）', 'カタログ全部（テスト）'), [('6966272711008','Facebook_UA')]),
]
num = lambda x: 0 if x in ('null', '', None) else float(x)
meta = collections.defaultdict(lambda: [0.0]*5)   # (name, day) -> cost, imp, clk, v3, atc
ids = collections.defaultdict(set)
for l in M:
    p = [x.strip('"') for x in next(csv.reader([l.strip()]))]
    day, camp, adset, ad, aid = p[0], p[1], p[2], p[3], p[4]
    for name, (c, a), _ in AS:
        if camp == c and adset == a:
            m = meta[(name, day)]
            for i, v in enumerate(p[5:10]): m[i] += num(v)
            ids[name].add(aid)
base_meta = collections.defaultdict(lambda: [0.0]*4)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    if '2026-12-03' <= r['date'] <= '2026-12-16':
        for name, _, _ in AS:
            if r['ad_id'] in ids[name]:
                b = base_meta[name]
                for i, f in enumerate(['cost', 'imp', 'link_clicks', 'video_3s']): b[i] += num(r[f])
sess = collections.defaultdict(lambda: [0]*4)
F = ['sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout']
for r in S['s']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['utm_campaign'], r['utm_content']) in keys:
            s = sess[(name, r['day'])]
            for i, f in enumerate(F): s[i] += int(r[f])
base_s = collections.defaultdict(lambda: [0]*4)
for r in S['b']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['utm_campaign'], r['utm_content']) in keys:
            s = base_s[name]
            for i, f in enumerate(F): s[i] += int(r[f])
# 商品の倍率（検算済みの表から）
PR = {'伸縮ガラスクリーナー': (1.05, 0.41), 'ナノガラス脱毛パッド': (1.33, 0.95), 'スマートノーズEMS美顔器': (0.64, 1.67), '4-in-1マルチクリーナー': (1.05, 1.80),
      'W固定スマホ車載ホルダー': (1.60, 0.70), 'ワイド水切りワイパー': (1.45, 1.70), '快適マジックインソール': (1.88, 1.66), '高見えレザードアポケット': (0.86, 0.65),
      'クリアビューレインガードフィルム': (0.75, 0.92), 'ポータブルヒートシーラー': (0.00, 1.33), '油膜除去＆撥水ガラスクリーナー': (None, 0.00), 'ソーラー充電式トランクセンサーライト': (None, 2.46)}
def pois_le(k, lam):
    return sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k + 1))
out = []; P = out.append
P('■ 広告セットごと（12/17・12/18 は終日／12/19 は 0時〜11時台の途中）。1人＝1人呼ぶ値段・カート＝広告から来た人がカートに入れる割合（Shopify）・元＝12/03〜12/16')
P('  広告セット｜1人 12/17・12/18・12/19｜元｜見せる値段 3日÷元｜クリック率 3日÷元｜カート 12/17・12/18・12/19｜元｜3日のカート（見込み・この数以下）｜印つき注文 3日')
R = {}
for name, _, _ in AS:
    row = [name]
    c3 = i3 = k3 = v3 = 0
    cpcs = []
    for d in DAYS:
        c, i, k, v, a = meta[(name, d)]
        cpcs.append(f"{c/k:.0f}" if k else '—'); c3 += c; i3 += i; k3 += k; v3 += v
    b = base_meta[name]
    bcpc = b[0]/b[2] if b[2] else None
    cpm_r = (c3/i3)/(b[0]/b[1]) if (i3 and b[1]) else None
    ctr_r = (k3/i3)/(b[2]/b[1]) if (i3 and b[1] and b[2]) else None
    carts = []; vs3 = ct3 = od3 = 0
    for d in DAYS:
        s = sess[(name, d)]; carts.append(f"{s[1]}/{s[0]}"); vs3 += s[0]; ct3 += s[1]; od3 += s[3]
    bs = base_s[name]
    bcart = bs[1]/bs[0] if bs[0] else None
    exp = bcart*vs3 if bcart else None
    pr = pois_le(ct3, exp) if exp else None
    R[name] = dict(cpc3=c3/k3 if k3 else None, bcpc=bcpc, cpm_r=cpm_r, ctr_r=ctr_r, cart3=ct3/vs3 if vs3 else None, bcart=bcart, exp=exp, pr=pr, vs3=vs3, ct3=ct3, od3=od3, cost3=c3,
                   vtr=v3/i3 if i3 else None, bvtr=b[3]/b[1] if b[1] else None, v2c=k3/v3 if v3 else None, bv2c=b[2]/b[3] if b[3] else None)
    P(f"  {name}｜{'・'.join(cpcs)}円｜{(f'{bcpc:.0f}円') if bcpc else '—'}｜{(f'×{cpm_r:.2f}') if cpm_r else '—'}｜{(f'×{ctr_r:.2f}') if ctr_r else '—'}｜{'・'.join(carts)}｜{(f'{bcart:.1%}') if bcart else '—'}｜{ct3}/{vs3}={(ct3/vs3 if vs3 else 0):.1%}（{(f'{exp:.1f}・{pr:.0%}') if exp else '—'}）｜{od3}")
P('')
P('■ 動画（3日）: 3秒まで見た÷表示 ↔ 元／見た人が押す ↔ 元')
for name, r in R.items():
    if r['vtr'] and r['bvtr']:
        P(f"  {name}｜{r['vtr']:.1%} ↔ {r['bvtr']:.1%}｜{r['v2c']:.1%} ↔ {r['bv2c']:.1%}")
P('')
P('■ 商品の倍率（全注文・検算済みの表）12/17・12/18')
for k, (a, b) in PR.items():
    P(f"  {k}｜{('%.2f' % a) if a is not None else '—'}・{b:.2f}")
open('bad3_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))

# 追記: 3日の「印つき注文」の売上と倍率（12/17・12/18 は data/daily/daily_utm_content.csv、12/19 は shop_1217_1219_raw.json の u）
# 原価は1個あたりの代表値（色・サイズで違う商品は代表値＝目安）
UC = {'伸縮ガラスクリーナー（主）': 1013, '伸縮ガラスクリーナー sabu': 1013, '伸縮ガラスクリーナー sabu 3': 1013, 'ナノガラス脱毛パッド２': 750, 'ナノガラス脱毛パッド２冬テスト': 750,
      'スマートノーズEMS美顔器 v2': 2453, '4-in-1マルチクリーナー': 2961, 'W固定スマホ車載ホルダー（主）': 1069, 'W固定スマホ車載ホルダー -sab': 1069, 'ワイド水切りワイパー': 963,
      '快適マジックインソール v4-2': 677, '高見えレザードアポケット v2': 666, 'クリアビューレインガードフィルム v2（12/18 で停止）': 798, 'クリアビューレインガードフィルム v2 - コピー': 798,
      'ポータブルヒートシーラー v3': 1119, '油膜除去＆撥水ガラスクリーナー': 877, 'ソーラー充電式トランクセンサーライト': 1214, 'カタログ全部（テスト）': 900}
tag = collections.defaultdict(lambda: [0, 0.0, 0])   # orders, sales(値引後), items
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['date'] in DAYS[:2]:
        for name, _, keys in AS:
            if (r['utm_campaign'], r['utm_content']) in keys:
                t = tag[name]; t[0] += int(r['orders']); t[1] += float(r['gross']) - abs(float(r['disc'])); t[2] += int(r['items'])
for r in S['u']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['order_utm_campaign'], r['order_utm_content']) in keys:
            t = tag[name]; t[0] += int(r['orders']); t[1] += float(r['gross_sales']) - abs(float(r['discounts'])); t[2] += int(r['net_items_sold'])
out2 = ['', '■ 3日（12/17〜12/19 の11時台）の印つき注文だけの倍率（原価は1個の代表値で置いた目安・印の無い注文は入らない）']
for name, _, _ in AS:
    c3 = sum(meta[(name, d)][0] for d in DAYS)
    o, s, it = tag[name]
    gm = s - it * UC[name]
    out2.append(f"  {name}｜広告費 {c3:,.0f}｜{o}注文{it}個｜売上 {s:,.0f}｜倍率 {(gm/c3) if c3 else 0:.2f}｜利益 {gm-c3:+,.0f}")
open('bad3_1219.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n'); print('\n'.join(out2))
