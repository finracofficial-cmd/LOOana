# -*- coding: utf-8 -*-
"""12/14 ユーザー「LOOTYの人気商品を全期間で季節毎に分析して今のシーズンはどんなものをだせば売れやすいのか」。
Muse への指示書（data/research/muse-research-brief-2026-12-14-season.txt）に入れる数字を作る。

入力（どれも実測を保存したもの。数字はここに書かない）
- shop_month_prod_1201_1213_raw.json : Shopify 商品×月（2025-12-01〜2026-12-13）orders・gross_sales・discounts・net_items_sold
- meta_camp_daily_1215_0331_raw.json : Meta キャンペーン×日（2025-12-15〜2026-03-31）
- data/daily/daily_ad_video.csv     : Meta 広告×日（2026-04-01〜）
- scripts/product_tabs.py の COST    : 今の原価（1つの商品に1つ。バリエーションで違う商品は代表値＝目安）
- 表に無い商品の原価: Shopify の今の unitCost（保温プレート・ポータブルミキサー・完全遮光フリル日傘）は
  shop_cost_extra_raw.json から読む

利益 ＝ 売上（値引後）− 原価×個数（net_items_sold・返品を引いた数）− 広告費。原価は今の値段で数えた目安。
カタログ全部（テスト）の広告費は商品に配らず、店の合計にだけ入れる。
"""
import ast, collections, csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))

def find(o):
    if isinstance(o, dict):
        if 'tableData' in o: return o
        for v in o.values():
            r = find(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r

nm = lambda t: re.sub(r'【[^】]*】', '', t or '(なし)').replace('LOOTY', '', 1).strip()
RENAME = {'4WAY 取り付けOK 小型瞬間冷却ハンディファン': '4WAY', '完全遮光・形状記憶・晴雨兼用・UV日傘': '完全遮光・形状記憶',
          '3WAYサーキュレーター扇風機': '3WAYサーキュレーター', '高吸水・速乾ヘアドライタオル': 'ヘアドライタオル',
          '完全遮光100%二段フリル日傘': '完全遮光フリル日傘', 'スマートノーズ': 'スマートノーズEMS美顔器',
          'ディスペンサー': '壁掛けディスペンサー', 'ソープディスペンサー': 'オートソープディスペンサー',
          'ネックマッサージャー2': 'ネックマッサージャー', 'ブランケット': '電気ブランケット（12月）', 'ブランケット2': '電気ブランケット（12月）',
          'カタログ全部（テスト） 夏以外': 'カタログ全部（テスト）'}
UNKNOWN_CAMP = {'クリーナー', 'マッサージ', 'ブラシ', '新しい売上キャンペーン', '新しい売上キャンペーン1'}
SKIP = ('VIP特典', '優先配送', '(なし)')

def pname(t):
    x = nm(t)
    if x.startswith('電気ブランケット'): return '電気ブランケット（12月）'
    if x.startswith('ふわふわ裏起毛あったかソックス'): return 'ふわふわ裏起毛あったかソックス'
    return RENAME.get(x, x)

def cname(c):
    if c in UNKNOWN_CAMP: return '（初期のキャンペーン・商品不明）'
    c = RENAME.get(c, c)
    c = re.sub(r'\s*[vV]\d+$', '', c)
    return RENAME.get(c, c)

# 原価
src = open(os.path.join(ROOT, 'scripts', 'product_tabs.py'), encoding='utf-8').read()
COST = {}
for n in ast.parse(src).body:
    if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', None) == 'COST':
        COST = ast.literal_eval(n.value)
ext = json.load(open(os.path.join(HERE, 'shop_cost_extra_raw.json'), encoding='utf-8'))
for x, node in (('保温プレート', 'a'), ('ポータブルミキサー', 'b'), ('完全遮光フリル日傘', 'c')):
    vs = [v for p in ext['data'][node]['nodes'] for v in p['variants']['nodes']]
    # 売れていた出品（最初に出る出品）の原価
    COST[x] = float(ext['data'][node]['nodes'][0 if x != 'ポータブルミキサー' else 1]['variants']['nodes'][0]['inventoryItem']['unitCost']['amount'])

KIND = {}
for k, xs in {
  '車まわり': ['W固定スマホ車載ホルダー', '伸縮ガラスクリーナー', '高見えレザーヘッドレストフック', '2WAYシートボックス', 'ワイド水切りワイパー', '伸縮ワックス洗車ブラシ',
             'マグネットドアクッション', 'クリアビューレインガードフィルム', '2WAY防眩サンバイザー', '360°マルチクリップ車載スマホホルダー', '高見えレザードアポケット',
             'すき間収納シートポケット', 'ワイパーリフレッシュツール', 'ドアサイド収納ボックス', '車用フロントガラス凍結防止カバー', '車用ヒートシートクッション',
             '高級車用ヘッドレスト＆腰用サポート'],
  '夏（暑さ・日差し・虫）': ['4WAY', '形状記憶日傘', '完全遮光・形状記憶', '害虫ブロッカー', '接触冷感UVパーカー', '卓上冷感クーラー', '5WAY腰掛けファン', '3WAYサーキュレーター',
             '接触冷感UVアームカバー', '完全遮光・接触冷感UVハット', '瞬間冷感ポンチョ', '瞬間冷却ハンディファン', '偏光・調光サングラス', '湯上がりガーゼワンピース', '完全遮光フリル日傘'],
  '美容・身だしなみ': ['ナノガラス脱毛パッド', 'ムダ毛シェーバー', '携帯電動シェーバー', 'スマートノーズEMS美顔器', 'むくみ取りかっさ', 'ナノガラス爪やすり', 'ビジュアル耳かき',
             '温感EMSフェイシャルワンド', '電動温熱カッサ', '電動眉シェーバー', 'ヘアドライタオル', 'UV歯ブラシ除菌器', '3D足臭リセットブラシ'],
  '足・腰・体': ['快適マジックインソール', '姿勢サポートチェア', 'バランスケアスリッパ', '健康サンダル', 'もちふわ肉球サンダル', 'ネックマッサージャー', 'リカバリーサンダル',
             'アーチフィット逆ヒールサンダル', 'シリコンホールド膝サポーター', '姿勢サポートベルト', '癒しの指圧マット'],
  '家・掃除・台所の道具': ['4-in-1マルチクリーナー', '壁掛けディスペンサー', 'ポータブルヒートシーラー', 'ナノバブルシャワーヘッド', 'コードレス毛玉クリーナー', 'ファスナー修理キット',
             'スライド式スティック茶こし', 'ロングニトリル家事手袋', 'クリア仕上げガラスクロス', 'オートソープディスペンサー', 'ジェットウォッシャー', '1秒折り畳みチェア',
             'ポータブルミキサー'],
  '冬（防寒・加湿・保温）': ['3WAY着る電気ブランケット', '防風あったか裏起毛パンツ', '裏起毛タッチ防寒グローブ', '充電式ダブルミスト卓上加湿器', 'コードレスダブルミスト加湿器',
             'ふわとろ高密度ブランケット', 'ハイウエストシェイプパンツ', 'スタイルアップインナー', '保温プレート', '電気ブランケット（12月）', 'ふわふわ裏起毛あったかソックス'],
  'その他': ['右打ち用グリップトレーナー']}.items():
    for x in xs: KIND[x] = k

SEASON = {'2025-12': '冬（12〜2月）', '2026-01': '冬（12〜2月）', '2026-02': '冬（12〜2月）', '2026-03': '春（3〜5月）', '2026-04': '春（3〜5月）',
          '2026-05': '春（3〜5月）', '2026-06': '夏（6〜8月）', '2026-07': '夏（6〜8月）', '2026-08': '夏（6〜8月）', '2026-09': '秋（9〜11月）',
          '2026-10': '秋（9〜11月）', '2026-11': '秋（9〜11月）', '2026-12': '今冬（12/1〜13）'}
SEASONS = ['冬（12〜2月）', '春（3〜5月）', '夏（6〜8月）', '秋（9〜11月）', '今冬（12/1〜13）']

# Shopify
rows = find(json.load(open(os.path.join(HERE, 'shop_month_prod_1201_1213_raw.json'), encoding='utf-8')))['tableData']['rows']
SALES = collections.defaultdict(lambda: [0.0, 0, 0])   # (月, 商品) → 売上・個数・注文
STORE = collections.defaultdict(lambda: [0.0, 0.0])   # 月 → 売上・原価
nocost = set()
for r in rows:
    mth = r['month'][:7]; x = pname(r['product_title'])
    net = float(r['gross_sales']) + float(r['discounts']); q = int(r['net_items_sold'] or 0); o = int(r['orders'] or 0)
    STORE[mth][0] += net
    if any(x.startswith(s) for s in SKIP):
        continue
    v = SALES[(mth, x)]; v[0] += net; v[1] += q; v[2] += o
    if x in COST: STORE[mth][1] += COST[x] * q
    elif q: nocost.add(x)
# Meta
AD = collections.defaultdict(float)   # (月, 商品) → 広告費
m = json.load(open(os.path.join(HERE, 'meta_camp_daily_1215_0331_raw.json'), encoding='utf-8'))
for l in m['data']['data'].splitlines()[1:]:
    p = l.strip().split(',')
    if p[2] != 'null': AD[(p[0][:7], cname(p[1]))] += float(p[2])
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'daily', 'daily_ad_video.csv'), encoding='utf-8')):
    if r['date'] <= '2026-12-13': AD[(r['date'][:7], cname(r['campaign']))] += float(r['cost'])
ADM = collections.defaultdict(float)
for (mth, x), v in AD.items(): ADM[mth] += v

out = []
def P(s=''):
    out.append(s); print(s)
P('LOOTY 季節ごとの売れ方（2025-12-15〜2026-12-13・Shopify 実売上×Meta 広告費）')
P('利益＝売上（値引後）−原価×個数−広告費。原価は今の値段・商品ごとに1つ（バリエーションで違う商品は代表値）＝目安。')
P('カタログ全部（テスト）の広告費は商品に配らず、店の行にだけ入れる。原価が分からない商品: ' + ('・'.join(sorted(nocost)) or 'なし'))
P()
P('■ 月ごと（店全体）  売上｜広告費｜粗利÷広告費（倍率）｜利益')
for mth in sorted(STORE):
    s, c = STORE[mth]; a = ADM[mth]
    P(f"  {mth}  {s:12,.0f}｜{a:11,.0f}｜{(s - c) / a if a else 0:5.2f}｜{s - c - a:+11,.0f}")
P()

def season_tab(key):
    T = collections.defaultdict(lambda: [0.0, 0, 0, 0.0, 0.0])   # 売上・個数・注文・広告費・原価
    for (mth, x), v in SALES.items():
        if SEASON.get(mth) == key:
            t = T[x]; t[0] += v[0]; t[1] += v[1]; t[2] += v[2]; t[4] += COST.get(x, 0) * v[1]
    for (mth, x), a in AD.items():
        if SEASON.get(mth) == key and x != 'カタログ全部（テスト）':
            T[x][3] += a
    return T

P('■ 季節×種類  売上｜広告費（カタログ除く）｜倍率｜利益｜売上の割合')
for key in SEASONS:
    T = season_tab(key); K = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for x, t in T.items():
        k = KIND.get(x, '（商品不明の広告）'); K[k][0] += t[0]; K[k][1] += t[3]; K[k][2] += t[4]
    tot = sum(v[0] for v in K.values()) or 1
    P(f"  {key}")
    for k, v in sorted(K.items(), key=lambda kv: -kv[1][0]):
        if v[0] < 1 and v[1] < 1: continue
        r = (v[0] - v[2]) / v[1] if v[1] else float('nan')
        P(f"    {k:14s} {v[0]:11,.0f}｜{v[1]:10,.0f}｜{r:5.2f}｜{v[0] - v[2] - v[1]:+11,.0f}｜{v[0] / tot:5.1%}")
P()

P('■ 季節ごとの上位（利益の多い順・10本）  売上｜個数｜広告費｜倍率｜利益｜種類')
for key in SEASONS:
    T = season_tab(key)
    L = sorted(((x, t) for x, t in T.items() if x in COST and t[0] > 0), key=lambda kv: -(kv[1][0] - kv[1][4] - kv[1][3]))
    P(f"  {key}")
    for x, t in L[:10]:
        r = (t[0] - t[4]) / t[3] if t[3] else float('nan')
        P(f"    {x:24s} {t[0]:11,.0f}｜{t[1]:5d}個｜{t[3]:10,.0f}｜{r:5.2f}｜{t[0] - t[4] - t[3]:+11,.0f}｜{KIND.get(x, '?')}")
    nc = [x for x, t in T.items() if x not in COST and t[0] > 0 and not x.startswith('（')]
    if nc: P(f"    （原価不明で並べていない: {'・'.join(nc)}）")
P()

P('■ 冬物（防寒・加湿・保温）の成績（広告費 1万円以上）')
for key in ('冬（12〜2月）', '秋（9〜11月）', '今冬（12/1〜13）'):
    T = season_tab(key)
    for x, t in sorted(T.items(), key=lambda kv: kv[1][0] - kv[1][4] - kv[1][3]):
        if KIND.get(x) == '冬（防寒・加湿・保温）' and t[3] >= 10000:
            r = (t[0] - t[4]) / t[3]
            P(f"    {key} {x:22s} 売上 {t[0]:9,.0f}｜広告費 {t[3]:9,.0f}｜倍率 {r:5.2f}｜利益 {t[0] - t[4] - t[3]:+9,.0f}")
P()

P('■ 月ごとの売上（千円・上位25商品）')
TOT = collections.Counter()
for (mth, x), v in SALES.items(): TOT[x] += v[0]
months = sorted(STORE)
P('    ' + ' '.join(m_[2:].replace('-', '') for m_ in months))
for x, _ in TOT.most_common(25):
    P(f"  {x[:16]:16s} " + ' '.join(f"{SALES[(m_, x)][0] / 1000:5.0f}" if SALES.get((m_, x)) and SALES[(m_, x)][0] else '    .' for m_ in months))

open(os.path.join(HERE, 'season_1214.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
