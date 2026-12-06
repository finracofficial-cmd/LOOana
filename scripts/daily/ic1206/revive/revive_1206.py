# -*- coding: utf-8 -*-
"""12/06 ユーザー「今広告とめてる商品をふくめて、新CRで復活を考えてる。全商品洗い出していまだしてもかてそうなやつあるかな？？」
考え方: 倍率 ＝ 来た1人から残る粗利 ÷ 1人呼ぶ値段。新しい動画で動かせるのは「1人呼ぶ値段」（押す人・見せる値段）で、
「来た1人から残る粗利」（ページで買われる割合×1注文の粗利）は商品とページの側。そこで商品ごとに、これまでの「残る粗利」を出し、
いまの新しい広告の「1人呼ぶ値段」（11/25〜12/05 に出した新しいキャンペーンの実績）で割って、いま出したら届きそうな倍率を当てはめる（見込みではなく当てはめ）。
入力: w1205.py（Shopify 商品別の売上・原価・広告費の積み直し・6/29〜12/05）・Meta キャンペーン×日（2/1〜11/30・12/01〜12/05）。期間は 7/17〜12/05（バリエーション別原価の日別がそろう範囲）"""
import io, contextlib, json, collections, datetime as dt
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1205.py').read(), g)
A, ALLD, agg, WIN, MAP, MULTI, PRICE, COST = g['A'], g['ALLD'], g['agg'], g['WIN'], g['MAP'], g['MULTI'], g['PRICE'], g['COST']
camps = lambda n: MULTI.get(n, (MAP.get(n, n),))
ALLD = [d for d in ALLD if d >= '2026-07-17']
M = collections.defaultdict(lambda: [0.0, 0.0, 0.0])     # (camp, date) -> cost, imp, clicks
for f in ['scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json', 'scripts/daily/ic1206/revive/meta_camp_daily_1201_1205_raw.json']:
    for l in json.load(open(f))['data']['data'].split('\n')[1:]:
        l = l.strip()
        if not l: continue
        head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1)
        if d < '2026-07-17' or d > '2026-12-05': continue
        v = M[(camp, d)]; v[0] += float(c); v[1] += 0 if i == 'null' else float(i); v[2] += 0 if k == 'null' else float(k)
DAY = {}
for d in ALLD:
    WIN['d' + d] = [d]; N1, D1, Q1, K1 = agg([d], 'd' + d); DAY[d] = (N1, K1, Q1)
names = sorted({n for n in set(PRICE) | set(MAP) | set(MULTI) if any(A([d], n) for d in ALLD)})
def clicks(n, ds): return sum(M[(c, d)][2] for c in camps(n) for d in ds)
def mcost(n, ds): return sum(M[(c, d)][0] for c in camps(n) for d in ds)
EN = [c['name'] for c in json.load(open('scripts/daily/ic1206/newcr/campaigns_enabled_1559_raw.json'))['data']['data']['results']]
rows = []; bad = []
for n in names:
    ds = [d for d in ALLD if A([d], n) > 0]
    a = {d: A([d], n) for d in ds}
    gp = {d: DAY[d][0].get(n, 0) - DAY[d][1].get(n, 0) for d in ds}
    qty = {d: DAY[d][2].get(n, 0) for d in ds}
    ad, mc = sum(a.values()), mcost(n, ds)
    if abs(ad - mc) > max(0.01 * ad, 200): bad.append((n, round(ad), round(mc)))
    def per(ix):
        aa = sum(a[d] for d in ix); gg = sum(gp[d] for d in ix); kk = clicks(n, ix)
        return dict(ad=aa, gp=gg, k=kk, q=sum(qty[d] for d in ix), m=gg / aa if aa else 0, cpc=aa / kk if kk else None, gpc=gg / kk if kk else None)
    last = ds[-1]
    rows.append(dict(n=n, first=ds[0], last=last, days=len(ds), all=per(ds), f14=per(ds[:14]), l14=per(ds[-14:]),
                     active=any(c in EN for c in camps(n)), rest=(dt.date(2026, 12, 5) - dt.date.fromisoformat(last)).days,
                     price=PRICE.get(n), cost=COST.get(n) if isinstance(COST.get(n), (int, float)) else None))
print('Meta と広告費の表が 1% 以上ずれた商品（キャンペーン名の対応の確認）:', bad or 'なし')
# いまの新しい広告の「1人呼ぶ値段」: 11/25〜12/05 に初めて広告費が出たキャンペーンの、出してから 12/05 までの合計
newc = collections.defaultdict(lambda: [0.0, 0.0])
firstday = {}
for (c, d), v in M.items():
    if v[0] > 0: firstday[c] = min(firstday.get(c, d), d)
for (c, d), v in M.items():
    if firstday.get(c, '0') >= '2026-11-25': newc[c][0] += v[0]; newc[c][1] += v[2]
X_all = sum(v[0] for v in newc.values()) / sum(v[1] for v in newc.values())
print('\n■ いまの新しい広告の 1人呼ぶ値段（11/25〜12/05 に出したキャンペーンの、出してから 12/05 まで）')
for c, v in sorted(newc.items(), key=lambda x: x[1][0] / max(x[1][1], 1)):
    print(f'  {c}（{firstday[c][5:]}〜）広告費 {v[0]:,.0f}・{v[1]:.0f}人・1人 {v[0]/v[1]:.0f}円')
print(f'  合計: 1人 {X_all:.0f}円')
xs = sorted(v[0] / v[1] for v in newc.values() if v[1] >= 30)
Xlo, Xmid, Xhi = 90, round(X_all), 150
json.dump(dict(rows=rows, X=X_all), open('scripts/daily/ic1206/revive/revive_1206.json', 'w'), ensure_ascii=False, indent=1)
print(f'\n当てはめに使う 1人呼ぶ値段: 安い場合 {Xlo}円（2WAY防眩サンバイザー・4-in-1マルチクリーナー・W固定スマホ車載ホルダーの水準）・ふつう {Xmid}円（上の合計）・高い場合 {Xhi}円')
SUMMER = {'4WAY', '形状記憶日傘', '害虫ブロッカー', '完全遮光・形状記憶', '卓上冷感クーラー', '接触冷感UVパーカー', '5WAY腰掛けファン', '接触冷感UVアームカバー',
          '完全遮光・接触冷感UVハット', '瞬間冷感ポンチョ', '3WAYサーキュレーター', '湯上がりガーゼワンピース', '偏光・調光サングラス', '瞬間冷却ハンディファン', '健康サンダル', 'もちふわ肉球サンダル', 'ヘアドライタオル', '1秒折り畳みチェア'}
print('\n■ 全商品（7/17〜12/05 に広告費があった商品）。残る粗利＝Shopify の粗利（売上−原価）÷ Meta のリンククリック')
print('  商品｜状態｜広告を出した日数・広告費・利益・通算の倍率｜来た1人から残る粗利: 通算・最初の14日・最後の14日（1人呼ぶ値段）｜いまの値段で当てはめた倍率: 90円・{0}円・150円（残る粗利は通算）｜クリック数'.format(Xmid))
def tag(r):
    if r['n'] in SUMMER: return '夏物'
    return ''
out = []
for r in sorted(rows, key=lambda r: -(r['all']['gpc'] or 0)):
    al, f, l = r['all'], r['f14'], r['l14']
    if not al['k']: continue
    st = '配信中' if r['active'] else f"止めて{r['rest']}日"
    fit = [al['gpc'] / x for x in (Xlo, Xmid, Xhi)]
    out.append((r, fit))
    print(f"  {r['n']}｜{st}{('・' + tag(r)) if tag(r) else ''}｜{r['days']}日・{al['ad']:,.0f}・{al['gp']-al['ad']:+,.0f}・{al['m']:.2f}｜"
          f"{al['gpc']:.0f}円・{f['gpc'] or 0:.0f}円（{f['cpc'] or 0:.0f}）・{l['gpc'] or 0:.0f}円（{l['cpc'] or 0:.0f}）｜{fit[0]:.2f}・{fit[1]:.2f}・{fit[2]:.2f}｜{al['k']:,.0f}")
json.dump([dict(n=r['n'], fit=fit) for r, fit in out], open('scripts/daily/ic1206/revive/revive_fit_1206.json', 'w'), ensure_ascii=False)

# ② 止めた商品で「いまの値段でも届きそう」な順。1.25・1.5 に要る 1人呼ぶ値段 ＝ 残る粗利 ÷ 1.25・÷ 1.5
NEWCR = {  # 止めたあと／落ちたあとに新しい動画（型 D）で出した記録（data/relaunch-log.csv と CLAUDE.md）
    '高見えレザーヘッドレストフック': 'v2〜v5 で新しい動画4回（10/27〜11/23 の通算 1.03・1人 150〜250円）',
    'UV歯ブラシ除菌器': 'v2 で新しい動画（11/22〜24・3日で停止）', 'コードレス毛玉クリーナー': 'v2 で新しい動画（11/22〜24・3日で停止）',
    '3WAY着る電気ブランケット': 'v2 で新しい動画（11/25・約9時間で停止）', '裏起毛タッチ防寒グローブ': 'V2 で新しい動画（4日 0.91）',
    'ビジュアル耳かき': 'v2 で新しい動画（2日 0.85）', 'ポータブルヒートシーラー': 'v2（D→C1・0.26）',
    '2WAYシートボックス': '同じ動画で3回（10/29・11/11・11/25 v2）・どれも10時間未満。新しい動画はまだ', '伸縮ワックス洗車ブラシ': '同じ広告A で再開（11/26〜27・倍率 0.45）。新しい動画はまだ',
}
print('\n■ 止めた商品（夏物を除く・クリック 200 以上）: 残る粗利の高い順。「要る値段」＝ 倍率 1.25・1.5 にするための 1人呼ぶ値段（残る粗利は通算と最後の14日の低いほう）')
print(f'  比べる相手: いまの新しい広告の 1人呼ぶ値段 {X_all:.0f}円（いちばん安かった 2WAY防眩サンバイザーで 122円・出した最初の3日は 80〜96円）')
for r in sorted(rows, key=lambda r: -min(r['all']['gpc'] or 0, r['l14']['gpc'] or 0)):
    if r['active'] or r['n'] in SUMMER or r['all']['k'] < 200: continue
    al, l = r['all'], r['l14']; lo = min(al['gpc'], l['gpc'] or al['gpc'])
    ok = '◎' if lo / X_all >= 1.25 else ('○' if al['gpc'] / X_all >= 1.25 else '')
    cr = (r['cost'] / r['price']) if r['cost'] and r['price'] else None
    print(f"  {ok:1} {r['n']}｜止めて{r['rest']}日｜通算 {al['m']:.2f}・利益 {al['gp']-al['ad']:+,.0f}・{al['q']:.0f}個・クリック {al['k']:,.0f}｜残る粗利 通算 {al['gpc']:.0f}円・最後の14日 {l['gpc'] or 0:.0f}円（その時の1人 {l['cpc'] or 0:.0f}円）｜要る値段 1.25: {lo/1.25:.0f}円・1.5: {lo/1.5:.0f}円｜"
          f"売価 {r['price']}・原価率 {('%.0f%%' % (cr*100)) if cr else '—'}｜{NEWCR.get(r['n'], '')}")
