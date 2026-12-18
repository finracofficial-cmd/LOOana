# -*- coding: utf-8 -*-
"""12/18 17時台 ユーザー「各商品別に今のパフォーマンスを見た上で何をしなきゃなのか、サイト全体のcvrを高めるには」
今日（0時〜17:08・途中）の商品ごとの広告費と印つきの注文、7日（12/11〜12/17）のページごとの買う割合、店全体の段ごとの数字。"""
import json, re, collections, math
out = []
def P(s=''): out.append(s)
S = json.load(open('shop_org_raw.json')); S = S.get('data', S)
M = json.load(open('meta_today_1708_raw.json'))['data']['data'].splitlines()[1:]
I = lambda x: int(float(x or 0))
CAMP = {'6982162094208': 'ナノガラス脱毛パッド', '52585638480412': 'スマートノーズEMS美顔器 v2', '52565416390612': '伸縮ガラスクリーナー',
        '6966272711008': 'カタログ全部（テスト）', '52564932932612': '4-in-1マルチクリーナー', '52592748435012': '高見えレザードアポケット v2',
        '52593388009812': 'ポータブルヒートシーラー v3', '52583270619412': 'ワイド水切りワイパー', '52550574686812': 'W固定スマホ車載ホルダー',
        '52593431593812': '携帯電動シェーバー v3', '52587769765412': 'クリアビューレインガードフィルム v2', '52592440552412': '快適マジックインソール v4-2'}
MN = {'ナノガラス脱毛パッド': 'ナノガラス脱毛パッド', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器 v2', '伸縮ガラスクリーナー': '伸縮ガラスクリーナー',
      'カタログ全部（テスト）': 'カタログ全部（テスト）', '4-in-1マルチクリーナー': '4-in-1マルチクリーナー', '高見えレザードアポケットv2': '高見えレザードアポケット v2',
      'ポータブルヒートシーラーv3': 'ポータブルヒートシーラー v3', 'ワイド水切りワイパー': 'ワイド水切りワイパー', 'W固定スマホ車載ホルダー': 'W固定スマホ車載ホルダー',
      '携帯電動シェーバーv3': '携帯電動シェーバー v3', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム v2', '快適マジックインソール v4': '快適マジックインソール v4-2',
      '360°マルチクリップ車載スマホホルダー': '360°マルチクリップ車載スマホホルダー（停止）', '2WAY防眩サンバイザー': '2WAY防眩サンバイザー（停止）'}
ad = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for l in M:
    v = l.strip().split(',')
    nm = MN[v[0]]
    for i, x in enumerate(v[2:7]): ad[nm][i] += 0 if x == 'null' else float(x)
tg = collections.defaultdict(lambda: [0, 0])
un = [0, 0]
for r in S['tu']['tableData']['rows']:
    c = r['order_utm_campaign']; s = I(r['gross_sales']) + I(r['discounts'])
    if c in CAMP: tg[CAMP[c]][0] += I(r['orders']); tg[CAMP[c]][1] += s
    else: un[0] += I(r['orders']); un[1] += s
ts = S['ts']['tableData']['rows'][0]; to = S['to']['tableData']['rows'][0]
sess, cart, chk, done = I(ts['sessions']), I(ts['sessions_with_cart_additions']), I(ts['sessions_that_reached_checkout']), I(ts['sessions_that_completed_checkout'])
sales = I(to['gross_sales']) + I(to['discounts']); cost = sum(v[0] for v in ad.values())
mu = sess * 0.03
P(f"■ 今日 0時〜17:08（途中）: 来訪 {sess}・カート {cart}（{cart/sess:.1%}）・決済画面 {chk}・購入 {done}｜注文 {to['orders']}（来訪×3% ＝ {mu:.1f}・幅 {mu-2*math.sqrt(mu):.0f}〜{mu+2*math.sqrt(mu):.0f}）｜売上（値引後）{sales:,}・広告費 {cost:,.0f}・売上÷広告費 {sales/cost:.2f}")
P(); P('■ 商品ごと（今日・途中）: 広告費｜クリック｜1人呼ぶ値段｜Meta のカート｜印つきの注文｜印つきの売上｜売上÷広告費')
for nm, v in sorted(ad.items(), key=lambda x: -x[1][0]):
    o, s = tg.get(nm, [0, 0])
    P(f"{nm}｜{v[0]:,.0f}｜{v[2]:.0f}｜{v[0]/v[2]:.0f}円｜{v[3]:.0f}｜{o}｜{s:,}｜{s/v[0]:.2f}")
P(f"印なし・メールなど｜—｜—｜—｜—｜{un[0]}｜{un[1]:,}｜—")
def pg(rows, title):
    P(); P(title)
    for r in rows:
        s = I(r['sessions'])
        if s < 100: continue
        c, k, d = I(r['sessions_with_cart_additions']), I(r['sessions_that_reached_checkout']), I(r['sessions_that_completed_checkout'])
        P(f"{r['landing_page_path'][:58]}｜{s}｜{c}（{c/s:.1%}）｜{k}｜{d}（{d/s:.2%}）｜決済画面→購入 {d/k:.0%}" if k else f"{r['landing_page_path'][:58]}｜{s}｜{c}｜0｜{d}")
pg(S['lp7']['tableData']['rows'], '■ 7日（12/11〜12/17）着いたページごと: 来訪｜カート（割合）｜決済画面｜購入（来訪あたり）')
P(); P('■ 店全体の段ごと: 来た100人 → カート → 決済画面 → 購入')
for lab, k in (('7日 12/11〜12/17', 'f7'), ('その前の4週 11/13〜12/10', 'f28')):
    r = S[k]['tableData']['rows'][0]; s = I(r['sessions'])
    c, q, d = I(r['sessions_with_cart_additions']), I(r['sessions_that_reached_checkout']), I(r['sessions_that_completed_checkout'])
    P(f"{lab}: 来訪 {s:,} → カート {c/s*100:.1f}人 → 決済画面 {q/s*100:.1f}人 → 購入 {d/s*100:.2f}人（決済画面からの完了 {d/q:.0%}・決済画面で買わなかった人 1日 {(q-d)/(7 if k=='f7' else 28):.0f}人）")
big = ['washable-reusable-fuzz-remover', 'vacuum-adsorption-car-mobile-phone', 'high-end-nose-massager-white', 'portable-small-wireless-mini-dust-blower']
bs = bd = 0; tot = I(S['f7']['tableData']['rows'][0]['sessions'])
for r in S['lp7']['tableData']['rows']:
    if any(b in r['landing_page_path'] for b in big): bs += I(r['sessions']); bd += I(r['sessions_that_completed_checkout'])
P(f"来訪の多い4ページ（ナノガラス脱毛パッド・W固定スマホ車載ホルダー・スマートノーズEMS美顔器・4-in-1マルチクリーナー）: 来訪 {bs:,}（全体の {bs/tot:.0%}）・購入 {bd}（{bd/bs:.2%}）｜この4ページが +0.5ポイントで 1日 +{bs*0.005/7:.1f}件")
d7 = I(S['f7']['tableData']['rows'][0]['sessions_that_completed_checkout'])
P(f"店全体の買う割合が1割上がると: 1日 +{d7/7*0.1:.1f}件")
open('org_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
