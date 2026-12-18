# -*- coding: utf-8 -*-
"""12/18 17時台 ユーザー「本数は Shopify からとってきて。1回の注文で2個購入の可能性がある」
今日（0時〜17:15・途中）を商品ごとに: 注文・個数・売上（値引後）・原価・広告費・粗利÷広告費。個数は Shopify の net_items_sold（VIP特典の行は除く）。"""
import json, re, collections
out = []
def P(s=''): out.append(s)
S = json.load(open('shop_h21_raw.json')); S = S.get('data', S)
M = json.load(open('meta_today_h21_raw.json'))['data']['data'].splitlines()[1:]
src = open('/home/user/LOOana/scripts/product_tabs.py', encoding='utf-8').read()
g = {}; exec(src[src.index('COST = {'):src.index('PRICE = {')], g); COST = dict(g['COST'])
I = lambda x: int(float(x or 0))
def short(t): return re.sub(r'【[^】]*】', '', t or '').replace('LOOTY', '').strip()
# バリエーションで原価が違うもの
VAR = {('ナノガラス脱毛パッド', 'ピュアホワイト'): 757, ('ナノガラス脱毛パッド', 'セージグリーン'): 757, ('ナノガラス脱毛パッド', 'マットブラック'): 740, ('ナノガラス脱毛パッド', 'ベイビーピンク'): 740,
       ('壁掛けディスペンサー', 'シルバー　3本セット'): 2604, ('むくみ取りかっさ', 'シルバー'): 1149}
OVER = {'ポータブルヒートシーラー': 1119, 'クリアビューレインガードフィルム': 798, '高見えレザードアポケット': 666, '2WAY防眩サンバイザー': 956, '携帯電動シェーバー': 1764}
def cost(nm, var):
    if (nm, var) in VAR: return VAR[(nm, var)]
    if nm in OVER: return OVER[nm]
    assert nm in COST, nm
    return COST[nm]
prod = collections.defaultdict(lambda: [0, 0, 0, 0])   # orders(行の合計), units, sales, cost
for r in S['pv']['tableData']['rows']:
    nm = short(r['product_title'])
    if not nm or nm.startswith('VIP特典'): continue
    u = I(r['net_items_sold']); s = I(r['gross_sales']) + I(r['discounts'])
    prod[nm][0] += I(r['orders']); prod[nm][1] += u; prod[nm][2] += s; prod[nm][3] += u * cost(nm, r['product_variant_title'])
# 注文の数は「印ごと×商品」の行から数える（色ちがいを1つの注文で買っても1と数える）
po = collections.defaultdict(int)
for r in S['up']['tableData']['rows']:
    nm = short(r['product_title'])
    if nm and not nm.startswith('VIP特典'): po[nm] += I(r['orders'])
for nm in prod: prod[nm][0] = po[nm]
AD = {}
MN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '高見えレザードアポケットv2': '高見えレザードアポケット', 'ポータブルヒートシーラーv3': 'ポータブルヒートシーラー',
      '携帯電動シェーバーv3': '携帯電動シェーバー', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', '油膜除去＆撥水ガラスクリーナー': '油膜除去＆撥水ガラスクリーナー', 'ソーラー充電式トランクセンサーライト': 'ソーラー充電式トランクセンサーライト', '快適マジックインソール v4': '快適マジックインソール'}
for l in M:
    v = l.strip().split(','); AD[MN.get(v[0], v[0])] = (float(v[1]), float(v[3]))
# カタログ全部（テスト）: 印つきの注文（utm_campaign 6966272711008）を商品ごとに
cat = [0, 0, 0, 0]
for r in S['up']['tableData']['rows']:
    nm = short(r['product_title'])
    if r['order_utm_campaign'] != '6966272711008' or not nm or nm.startswith('VIP特典'): continue
    u = I(r['net_items_sold']); cat[0] += I(r['orders']); cat[1] += u; cat[2] += I(r['gross_sales']) + I(r['discounts'])
    cat[3] += u * (2604 if '壁掛けディスペンサー' in nm else cost(nm, None))
to = S['to']['tableData']['rows'][0]; ts = S['ts']['tableData']['rows'][0]
tot_ad = sum(a for a, _ in AD.values()); tot_s = I(to['gross_sales']) + I(to['discounts'])
tot_c = sum(v[3] for v in prod.values()); tot_u = sum(v[1] for v in prod.values())
P(f"■ 今日 0時〜21:2x（途中）: 注文 {to['orders']}・個数 {tot_u}・売上（値引後）{tot_s:,}・原価 {tot_c:,}・広告費 {tot_ad:,.0f}（21:2x 時点）・粗利÷広告費 {(tot_s-tot_c)/tot_ad:.2f}・利益 {tot_s-tot_c-tot_ad:+,.0f}｜来訪 {ts['sessions']}")
P(); P('■ 商品ごと（Shopify の注文・個数）: 注文｜個数｜売上（値引後）｜原価｜広告費｜1人呼ぶ値段｜粗利÷広告費｜利益')
names = sorted(set(prod) | {k for k in AD if k != 'カタログ全部（テスト）'}, key=lambda k: -AD.get(k, (0, 0))[0])
for nm in names:
    o, u, s, c = prod.get(nm, [0, 0, 0, 0]); a, k = AD.get(nm, (0, 0))
    P(f"{nm}｜{o}｜{u}｜{s:,}｜{c:,}｜{a:,.0f}｜{(str(round(a/k))+'円') if k else '—'}｜{((s-c)/a if a else 0):.2f}｜{s-c-a:+,.0f}" if a else f"{nm}（広告なし）｜{o}｜{u}｜{s:,}｜{c:,}｜0｜—｜—｜{s-c:+,.0f}")
a, k = AD['カタログ全部（テスト）']
P(f"カタログ全部（テスト）（印つきの注文）｜{cat[0]}｜{cat[1]}｜{cat[2]:,}｜{cat[3]:,}｜{a:,.0f}｜{a/k:.0f}円｜{(cat[2]-cat[3])/a:.2f}｜{cat[2]-cat[3]-a:+,.0f}（売上は上の商品の行にも入っている）")
P('（注文＝その商品を含む注文の数・個数＝Shopify の net_items_sold〔VIP特典の行は除く〕。途中の数字）')
open('today_h21_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
