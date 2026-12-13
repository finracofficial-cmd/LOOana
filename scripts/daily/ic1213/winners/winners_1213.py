# -*- coding: utf-8 -*-
"""12/13 11時台 ユーザー「今売れている商品、売れ続けている商品の特徴を整理して、何を出せばあたるのかを教えてくれ」。
入力: w1212.py（data/daily/*.csv・6/29〜12/12）・data/daily/daily_ad_video.csv（広告ごと日ごと・4/1〜）・
同じフォルダの shop_prod_orders_0717_1212_raw.json（商品ごとの注文数と個数・7/17〜12/12）。
利益＝売上（値引後）−原価−その商品の広告費（カタログ全部（テスト）の広告費は商品に配らない）。
「当たりの週」＝その商品の利益が 1万円/日以上の7日（12/12 で終わる7日ずつ・7/19〜）。種類の分け方は Claude の判断。"""
import io, contextlib, os, csv, json, re, collections, statistics as st
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1212.py').read(), g)
A, ALLD, agg, WIN, S, MAP, MULTI = g['A'], g['ALLD'], g['agg'], g['WIN'], g['S'], g['MAP'], g['MULTI']
assert ALLD[-1] == '2026-12-12'
MULTI['携帯電動シェーバー'] = ('携帯電動シェーバー', '携帯電動シェーバーv2')
FALLBACK = collections.Counter()
_qty = g['qty']
def _qty2(n, days, key):   # バリエーション別の記録が無い古い日（例: むくみ取りかっさ 10/24 以前）は、1つの値段と表の原価で数える（ここだけの直し）
    try: return _qty(n, days, key)
    except AssertionError:
        if n not in g['VARC']: raise
        gg = sum(S[n][d][0] for d in days if d in S[n]); q = round(gg / g['PRICE'][n]); FALLBACK[n] += 1
        return q, q * g['COST'].get(n, g['VARC'][n][0])
g['qty'] = _qty2   # w の MAP は v2 だけ＝旧キャンペーンも足す（ここだけの直し）
PROD = (set(S) | set(MAP) | set(MULTI)) - {'優先配送', ''}
camps = lambda x: MULTI[x] if x in MULTI else (MAP.get(x, x),)
KIND = {}
for k, xs in {
  '車まわり': ['W固定スマホ車載ホルダー', '伸縮ガラスクリーナー', '高見えレザーヘッドレストフック', '2WAYシートボックス', 'ワイド水切りワイパー', '伸縮ワックス洗車ブラシ',
             'マグネットドアクッション', 'クリアビューレインガードフィルム', '2WAY防眩サンバイザー', '360°マルチクリップ車載スマホホルダー', '高見えレザードアポケット',
             'すき間収納シートポケット', 'ワイパーリフレッシュツール', 'ドアサイド収納ボックス', '車用フロントガラス凍結防止カバー'],
  '夏（暑さ・日差し・虫）': ['4WAY', '形状記憶日傘', '完全遮光・形状記憶', '害虫ブロッカー', '接触冷感UVパーカー', '卓上冷感クーラー', '5WAY腰掛けファン', '3WAYサーキュレーター',
             '接触冷感UVアームカバー', '完全遮光・接触冷感UVハット', '瞬間冷感ポンチョ', '瞬間冷却ハンディファン', '偏光・調光サングラス', '湯上がりガーゼワンピース'],
  '美容・身だしなみ': ['ナノガラス脱毛パッド', 'ムダ毛シェーバー', '携帯電動シェーバー', 'スマートノーズEMS美顔器', 'むくみ取りかっさ', 'ナノガラス爪やすり', 'ビジュアル耳かき',
             '温感EMSフェイシャルワンド', '電動温熱カッサ', '電動眉シェーバー', 'ヘアドライタオル', 'UV歯ブラシ除菌器', '3D足臭リセットブラシ'],
  '足・腰・体': ['快適マジックインソール', '姿勢サポートチェア', 'バランスケアスリッパ', '健康サンダル', 'もちふわ肉球サンダル', 'ネックマッサージャー', 'リカバリーサンダル',
             'アーチフィット逆ヒールサンダル', 'シリコンホールド膝サポーター', '姿勢サポートベルト', '癒しの指圧マット'],
  '家・掃除の道具': ['4-in-1マルチクリーナー', '壁掛けディスペンサー', 'ポータブルヒートシーラー', 'ナノバブルシャワーヘッド', 'コードレス毛玉クリーナー', 'ファスナー修理キット',
             'スライド式スティック茶こし', 'ロングニトリル家事手袋', 'クリア仕上げガラスクロス', 'オートソープディスペンサー', 'ジェットウォッシャー', '1秒折り畳みチェア'],
  '冬（防寒・加湿）': ['3WAY着る電気ブランケット', '防風あったか裏起毛パンツ', '裏起毛タッチ防寒グローブ', '充電式ダブルミスト卓上加湿器', 'コードレスダブルミスト加湿器',
             'ふわとろ高密度ブランケット', 'ハイウエストシェイプパンツ', 'スタイルアップインナー'],
  'その他': ['右打ち用グリップトレーナー']}.items():
    for x in xs: KIND[x] = k
miss = sorted(x for x in PROD if x not in KIND); assert not miss, miss
out = []
def P(s=''): print(s); out.append(s)
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return N, DC, Q, K
# 週ごとの利益/日
W = []; i = len(ALLD)
while i - 7 >= 0 and ALLD[i - 7] >= '2026-07-17': W.append(ALLD[i - 7:i]); i -= 7
W.reverse()
PW = []
for w in W:
    N, DC, Q, K = tot(w); r = {}
    for x in PROD:
        ad = A(w, x); gp = N.get(x, 0) - K.get(x, 0)
        if ad or gp: r[x] = (gp - ad) / 7
    PW.append(r)
# 全期間（6/29〜）の売上・原価
AL = [d for d in ALLD if d >= '2026-07-17']   # バリエーション別の記録は 7/17 から
NA, DCA, QA, KA = tot(AL)
# Meta 広告ごと日ごと → キャンペーン×日
MV = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0, 0]))
for rr in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    v = MV[rr['campaign']][rr['date']]
    v[0] += float(rr['cost']); v[1] += int(rr['imp'] or 0); v[2] += int(rr['link_clicks'] or 0); v[3] += int(rr['video_3s'] or 0)
def meta(x, days=None):
    t = [0.0, 0, 0, 0]
    for c in camps(x):
        for d, v in MV.get(c, {}).items():
            if days is None or d in days:
                for j in range(4): t[j] += v[j]
    return t
def mdays(x):
    return sorted({d for c in camps(x) for d, v in MV.get(c, {}).items() if v[0] > 0})
# Shopify 注文数・個数（7/17〜12/12）
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
nm0 = nm; nm = lambda t: '4WAY' if nm0(t).startswith('4WAY 取り付けOK') else ('完全遮光・形状記憶' if nm0(t).startswith('完全遮光・形状記憶') else nm0(t))
OQ = {}
for rr in json.load(open(D0 + 'shop_prod_orders_0717_1212_raw.json'))['data']['p']['tableData']['rows']:
    if rr['product_title']: OQ[nm(rr['product_title'])] = (int(rr['orders']), int(rr['net_items_sold']), int(rr['gross_sales']))
REN = {'3WAYサーキュレーター扇風機': '3WAYサーキュレーター', '高吸水・速乾ヘアドライタオル': 'ヘアドライタオル', '瞬間冷却ハンディファン': '瞬間冷却ハンディファン'}
for a_, b_ in REN.items():
    if a_ in OQ: OQ[b_] = OQ.pop(a_)
L14 = ALLD[-14:]
NL, DCL, QL, KL = tot(L14)
rows = []
for x in sorted(PROD):
    wk = [r.get(x) for r in PW]
    hits = [j for j, p in enumerate(wk) if p is not None and p >= 10000]
    best = cur = (1 if hits else 0)
    for a_, b_ in zip(hits, hits[1:]):
        cur = cur + 1 if b_ == a_ + 1 else 1; best = max(best, cur)
    prof = sum(p for p in wk if p is not None) * 7
    adall = A(AL, x)
    md = mdays(x); first = md[0] if md else None
    gross = NA.get(x, 0) + DCA.get(x, 0); cr = KA.get(x, 0) / gross if gross else None
    o = OQ.get(x); upo = o[1] / o[0] if o and o[0] >= 10 else None
    price = (o[2] / o[1]) if o and o[1] else None
    f2 = meta(x, set(md[:2])) if md else [0, 0, 0, 0]; t3 = f2[2] / f2[3] if f2[3] >= 200 else None
    f14d = md[:14] if md else []
    m14 = meta(x, set(f14d)); cpc14 = m14[0] / m14[2] if m14[2] >= 50 else None
    if first and first >= '2026-06-29':
        dd = [d for d in ALLD if d >= first][:14]; N_, DC_, Q_, K_ = tot(dd)
        gp14 = N_.get(x, 0) - K_.get(x, 0); ad14 = A(dd, x); r14 = gp14 / ad14 if ad14 else None
        mm = meta(x, set(dd)); gpc14 = gp14 / mm[2] if mm[2] >= 50 else None
    else: r14 = gpc14 = None
    gpl = NL.get(x, 0) - KL.get(x, 0); adl = A(L14, x); ml = meta(x, set(L14))
    rows.append(dict(x=x, kind=KIND[x], nh=len(hits), best=best, prof=prof, ad=adall, first=first, cr=cr, upo=upo, price=price, t3=t3, cpc14=cpc14,
                     r14=r14, gpc14=gpc14, pl=(gpl - adl) / 14, rl=(gpl / adl if adl else None), cpcl=(ml[0] / ml[2] if ml[2] >= 50 else None),
                     gpcl=(gpl / ml[2] if ml[2] >= 50 else None), adl=adl / 14))
def grp(r):
    if r['nh'] >= 6: return '柱（当たりの週 6週以上）'
    if r['nh'] >= 1: return '短い当たり（1〜5週）'
    if r['ad'] >= 30000: return '外れ（広告費 3万円以上・当たりの週 0）'
    return None
f = lambda v, s='{:.2f}': '—' if v is None else s.format(v)
P(f'■ 商品ごと（当たりの週＝利益 1万円/日以上の7日・{W[0][0]}〜{W[-1][-1]}・{len(W)}週。Meta の最初の配信日は 4/1 からの記録）')
P('  商品｜種類｜当たりの週（続けて最長）｜7/17〜の利益｜売価｜原価率｜1注文の個数｜最初の2日の③｜最初の14日: 1人呼ぶ値段・来た1人から残る粗利・倍率｜直近14日: 利益/日・倍率・1人呼ぶ値段・残る粗利')
G = collections.defaultdict(list)
for r in sorted(rows, key=lambda r: (-r['nh'], -r['prof'])):
    k = grp(r)
    if not k: continue
    G[k].append(r)
for k in ('柱（当たりの週 6週以上）', '短い当たり（1〜5週）', '外れ（広告費 3万円以上・当たりの週 0）'):
    P(f'  ── {k} {len(G[k])}本')
    for r in G[k]:
        P(f"  {r['x']}｜{r['kind']}｜{r['nh']}週（{r['best']}）｜{r['prof']:+,.0f}｜{f(r['price'], '{:,.0f}')}｜{f(r['cr'], '{:.0%}')}｜{f(r['upo'])}｜{f(r['t3'], '{:.1%}')}｜"
          f"{f(r['cpc14'], '{:.0f}円')}・{f(r['gpc14'], '{:.0f}円')}・{f(r['r14'])}｜{r['pl']:+,.0f}・{f(r['rl'])}・{f(r['cpcl'], '{:.0f}円')}・{f(r['gpcl'], '{:.0f}円')}（最初 {r['first']}）")
P(); P('■ かたまりごとの真ん中の値（無い値は除く）')
for k in ('柱（当たりの週 6週以上）', '短い当たり（1〜5週）', '外れ（広告費 3万円以上・当たりの週 0）'):
    rs = G[k]
    def med(key):
        v = [r[key] for r in rs if r[key] is not None]
        return (st.median(v), len(v)) if v else (None, 0)
    kinds = collections.Counter(r['kind'] for r in rs)
    P(f"  {k}: 売価 {f(med('price')[0], '{:,.0f}')}・原価率 {f(med('cr')[0], '{:.0%}')}・1注文の個数 {f(med('upo')[0])}・最初の2日の③ {f(med('t3')[0], '{:.1%}')}（{med('t3')[1]}本）・"
      f"最初の14日 1人 {f(med('cpc14')[0], '{:.0f}円')}（{med('cpc14')[1]}本）・残る粗利 {f(med('gpc14')[0], '{:.0f}円')}（{med('gpc14')[1]}本）・倍率 {f(med('r14')[0])}｜種類 " + '・'.join(f'{a} {b}' for a, b in kinds.most_common()))
# 7/17 以降に最初の配信がある商品で、種類・原価率・1注文の個数・③ ごとの当たりの率
P(); P('■ 7/17 以降に初めて出した商品（出し直しは数えない）で、何が当たりと関係していたか')
NEW = [r for r in rows if r['first'] and r['first'] >= '2026-07-17' and grp(r)]
def rate(lab, pred):
    s = [r for r in NEW if pred(r)]; h = [r for r in s if r['nh'] >= 1]
    P(f"  {lab}: {len(h)}/{len(s)} 本が当たり（{'・'.join(r['x'] for r in h)}）")
for k in ['車まわり', '夏（暑さ・日差し・虫）', '美容・身だしなみ', '足・腰・体', '家・掃除の道具', '冬（防寒・加湿）', 'その他']:
    rate(f'種類 {k}', lambda r, k=k: r['kind'] == k)
rate('原価率 25% 以下', lambda r: r['cr'] is not None and r['cr'] <= 0.25)
rate('原価率 25% 超', lambda r: r['cr'] is not None and r['cr'] > 0.25)
rate('1注文の個数 1.15 以上', lambda r: r['upo'] is not None and r['upo'] >= 1.15)
rate('1注文の個数 1.15 未満', lambda r: r['upo'] is not None and r['upo'] < 1.15)
rate('最初の2日の③ 8% 以上', lambda r: r['t3'] is not None and r['t3'] >= 0.08)
rate('最初の2日の③ 8% 未満', lambda r: r['t3'] is not None and r['t3'] < 0.08)
rate('最初の14日 来た1人から残る粗利 170円 以上', lambda r: r['gpc14'] is not None and r['gpc14'] >= 170)
rate('最初の14日 来た1人から残る粗利 170円 未満', lambda r: r['gpc14'] is not None and r['gpc14'] < 170)
rate('売価 4,980円 以上', lambda r: r['price'] is not None and r['price'] >= 4900)
rate('売価 3,980円 前後', lambda r: r['price'] is not None and r['price'] < 4900)
P(); P('■ 今（直近14日 11/29〜12/12）利益の出ている商品（広告費のあった商品・利益/日の順）')
for r in sorted([r for r in rows if r['adl'] > 0], key=lambda r: -r['pl']):
    P(f"  {r['x']}｜{r['kind']}｜利益 {r['pl']:+,.0f}/日・倍率 {f(r['rl'])}・広告費 {r['adl']:,.0f}/日・1人 {f(r['cpcl'], '{:.0f}円')}・残る粗利 {f(r['gpcl'], '{:.0f}円')}・当たりの週 {r['nh']}")
P(f'（バリエーション別の記録が無い窓を1つの原価で数えた回数: {dict(FALLBACK)}）')
open(D0 + 'winners_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
