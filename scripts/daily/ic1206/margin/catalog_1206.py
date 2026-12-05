# -*- coding: utf-8 -*-
"""カタログ全部（テスト）の売上を Shopify で測る（12/06 に分かった: FROM sales … GROUP BY order_utm_campaign が使える。広告のリンクの utm_campaign に Meta のキャンペーンID が入っている）。
注意: 「最後に来たときの印」で数えた売上。広告を見てあとで別の入口から買った分は入らない（どのキャンペーンも同じ条件）。原価は w1205.py の原価表（組み合わせで原価が違う商品は高いほう）。"""
import io, contextlib, json, os, re, csv, collections, datetime as dt
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1205.py').read(), g)
COST, ALLD = g['COST'], g['ALLD']; D = 'scripts/daily/ic1206/margin/'
out = []
def P(s=''): print(s); out.append(s)
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
AD = collections.defaultdict(dict)
for r in csv.DictReader(open('data/daily/daily_ad.csv')): AD[r['campaign']][r['date']] = float(r['cost'])
CAT = 'カタログ全部（テスト）'; D30 = ALLD[-30:]; D7 = ALLD[-7:]
# 30日の商品の中身 → 原価
rows = json.load(open(D + 'catalog_prod_30d_raw.json'))['rows']; s = k = q = o_ = 0; miss = []
VC = {'ナノガラス脱毛パッド': 757, '壁掛けディスペンサー': 2604, '高見えレザーヘッドレストフック': 732, 'クリア仕上げガラスクロス': 836}
for t, o, gr, dc, n in rows:
    if not t or t.startswith('VIP特典'): continue
    name = nm(t); gr, dc, n = int(gr), int(dc), int(n); c = 0 if name == '優先配送' else VC.get(name, COST.get(name))
    if c is None: miss.append(name); continue
    s += gr + dc; k += c * n; q += n
assert not miss, miss
t30 = [r for r in json.load(open(D + 'sales_utm_a_raw.json'))['rows'] if r[0] == '6966272711008'][0]; assert int(t30[2]) + int(t30[3]) == s, (t30, s)
a30 = sum(AD[CAT].get(d, 0) for d in D30); cr = k / s
P(f"■ カタログ全部（テスト）の30日（{D30[0][5:]}〜{D30[-1][5:]}・Shopify の order_utm_campaign で測った売上）")
P(f"  {t30[1]}注文・{q}個・売上 {s:,}・原価 {k:,}（{cr:.1%}）・広告費 {a30:,.0f}（{a30/30:,.0f}/日）→ 売上÷広告費 {s/a30:.2f}・倍率 {(s-k)/a30:.2f}・利益 {s-k-a30:+,.0f}（{(s-k-a30)/30:+,.0f}/日）")
P('  売れた商品（個数）: ' + '・'.join(f"{nm(t)} {n}" for t, o, gr, dc, n in rows if t and not t.startswith('VIP特典') and int(gr))[:900])
t7 = [r for r in json.load(open(D + 'utm_sales_7d_raw.json'))['rows'] if r[0] == '6966272711008'][0]; s7 = int(t7[2]) + int(t7[3]); a7 = sum(AD[CAT].get(d, 0) for d in D7)
P(f"  7日（{D7[0][5:]}〜{D7[-1][5:]}）: {t7[1]}注文・売上 {s7:,}・広告費 {a7:,.0f} → 売上÷広告費 {s7/a7:.2f}・倍率（原価の割合は30日と同じ {cr:.0%} として）{s7*(1-cr)/a7:.2f}・利益 {s7*(1-cr)-a7:+,.0f}")
P('  週ごと（月曜はじまり）: ' + '・'.join(
    (lambda w, o, gr, dc: (lambda ds: f"{w[5:]}〜 {o}注文・売上 {int(gr)+int(dc):,}・広告費 {sum(AD[CAT].get(d,0) for d in ds):,.0f}・倍率 {(int(gr)+int(dc))*(1-cr)/max(1,sum(AD[CAT].get(d,0) for d in ds)):.2f}")([(dt.date.fromisoformat(w) + dt.timedelta(i)).isoformat() for i in range(7)]))(*r) for r in json.load(open(D + 'catalog_weekly_raw.json'))['rows']))
# 同じ物差し（utm で測った売上 ÷ 広告費）でほかのキャンペーンと並べる
ID = {'52565416390612': '伸縮ガラスクリーナー', '6982162094208': 'ナノガラス脱毛パッド', '52588964154012': '2WAY防眩サンバイザー', '52550574686812': 'W固定スマホ車載ホルダー', '52585638480412': 'スマートノーズEMS美顔器v2', '52564932932612': '4-in-1マルチクリーナー',
      '52587769765412': 'クリアビューレインガードフィルムv2', '52583270619412': 'ワイド水切りワイパー', '52585861143812': '快適マジックインソール v3', '52589489886412': 'ナノガラス爪やすり', '52585951025212': '360°マルチクリップ車載スマホホルダー', '52590196862412': 'ワイパーリフレッシュツール', '6966272711008': CAT}
P('■ 同じ物差し（utm で測った売上 ÷ そのキャンペーンの広告費）で並べる: 30日｜7日')
u30 = {r[0]: (int(r[1]), int(r[2]) + int(r[3])) for r in json.load(open(D + 'sales_utm_a_raw.json'))['rows']}; u7 = {r[0]: (int(r[1]), int(r[2]) + int(r[3])) for r in json.load(open(D + 'utm_sales_7d_raw.json'))['rows']}
for i, n in sorted(ID.items(), key=lambda x: -sum(AD[x[1]].get(d, 0) for d in D7)):
    a3 = sum(AD[n].get(d, 0) for d in D30); a7_ = sum(AD[n].get(d, 0) for d in D7); x3 = u30.get(i, (0, 0)); x7 = u7.get(i, (0, 0))
    P(f"  {n}: 30日 {x3[0]}注文・売上 {x3[1]:,} ÷ 広告費 {a3:,.0f} ＝ {x3[1]/a3 if a3 else 0:.2f}｜7日 {x7[0]}注文・{x7[1]:,} ÷ {a7_:,.0f} ＝ {x7[1]/a7_ if a7_ else 0:.2f}")
tot30 = sum(v[1] for v in u30.values()); no = u30.get('', (0, 0)); allad = sum(sum(v.get(d, 0) for d in D30) for v in AD.values())
P(f"  30日の合計（上位40の入口）: 売上 {tot30:,}・うち印なし（utm なし）{no[0]}注文・{no[1]:,}（{no[1]/tot30:.1%}）＝" + '・'.join(f"{r[0] or '参照元なし'} {r[1]}注文 {int(r[2])+int(r[3]):,}" for r in json.load(open(D + 'noutm_prod_30d_raw.json'))['rows']))
sw = json.load(open(D + 'search_weekly_raw.json'))['rows']
P('■ 検索からの来訪（週・月曜はじまり）: ' + '・'.join(f"{r[0][5:]}〜 来訪 {r[1]}・購入 {r[3]}" for r in sw))
ss = {r[0]: r for r in json.load(open(D + 'sess_src_30d_raw.json'))['rows']}
P(f"  30日（11/06〜12/05）: 検索 来訪 {ss['search'][1]}・購入 {ss['search'][3]}（{int(ss['search'][3])/int(ss['search'][1]):.2%}）／メール 来訪 {ss['email'][1]}・購入 {ss['email'][3]}／social {ss['social'][1]}・{ss['social'][3]}（{int(ss['social'][3])/int(ss['social'][1]):.2%}）／direct {ss['direct'][1]}・{ss['direct'][3]}（{int(ss['direct'][3])/int(ss['direct'][1]):.2%}）")
open(D + 'catalog_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
