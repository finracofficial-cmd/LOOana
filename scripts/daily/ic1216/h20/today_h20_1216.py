# -*- coding: utf-8 -*-
"""12/16 20:44 ユーザー「人数かける3%でも微妙？パフォーマンスとしてな」
今日 0時〜20:44 を「来訪×3%」と比べる＋故障の印4つ。数字は保存した取得結果から読む（手で写さない）。"""
import json, math, datetime
S = json.load(open('shop_h20_raw.json'))['data']
M = json.load(open('meta_h20_raw.json'))['data']['data'].splitlines()[1:]
L = json.load(open('lp_orders_h20_raw.json'))['data']
out = []; P = out.append
ses = {int(r['hour_of_day']): r for r in S['s']['tableData']['rows']}
odr = {int(r['hour_of_day']): r for r in S['o']['tableData']['rows']}
f = lambda v: float(v) if v not in ('null', '') else 0.0
meta = {}
for l in M:
    p = l.strip().split(','); h = int(p[1].strip('"')[:2]); meta[h] = [f(x) for x in p[2:6]]
def blk(a, b):
    s = sum(int(ses[h]['sessions']) for h in range(a, b + 1) if h in ses)
    c = sum(int(ses[h]['sessions_with_cart_additions']) for h in range(a, b + 1) if h in ses)
    o = sum(int(odr[h]['orders']) for h in range(a, b + 1) if h in odr)
    n = sum(float(odr[h]['gross_sales']) + float(odr[h]['discounts']) for h in range(a, b + 1) if h in odr)
    m = [sum(meta[h][i] for h in range(a, b + 1) if h in meta) for i in range(4)]
    return s, c, o, n, m
P('■ 12/16 0時〜20:44（20時台は途中）')
P('時間帯｜来訪｜カート｜注文｜来訪×3%（幅 ±2√）｜注文÷来訪｜売上（値引後）｜広告費｜売上÷広告費｜1人呼ぶ値段｜着いた数÷クリック')
for nm, a, b in [('0〜12時台', 0, 12), ('13〜17時台', 13, 17), ('18〜20時台', 18, 20), ('0〜20時台', 0, 20)]:
    s, c, o, n, m = blk(a, b); e = s * 0.03; w = 2 * math.sqrt(e)
    P(f"{nm}｜{s}｜{c}（{c/s:.1%}）｜{o}｜{e:.1f}（{max(0,e-w):.0f}〜{e+w:.0f}）｜{o/s:.2%}｜{n:,.0f}｜{m[0]:,.0f}｜{n/m[0]:.2f}｜{m[0]/m[2]:.0f}円｜{m[3]/m[2]:.2f}")
s, c, o, n, m = blk(0, 20)
GM = 0.736  # 店の粗利率（CLAUDE.md・目安）
gp = n * GM / o; cps = m[0] / s
P(''); P('■ 3% でも儲けが薄い理由（目安・粗利率 73.6% で置いた）')
P(f"1注文の売上 {n/o:,.0f}円・1注文の粗利 約{gp:,.0f}円｜来訪1人あたりの広告費 {cps:.1f}円（クリック1回 {m[0]/m[2]:.0f}円）｜1注文あたりの広告費 {m[0]/o:,.0f}円")
P(f"今日の倍率（粗利÷広告費・目安） {n*GM/m[0]:.2f}・利益（目安） {n*GM-m[0]:,.0f}円")
for R in (1.25, 1.5, 1.69):
    P(f"倍率 {R} に要る: 今の呼ぶ値段のまま → 来訪あたり購入 {R*cps/gp:.2%}｜3% のまま → 来訪1人あたり {gp*0.03/R:.0f}円（クリック1回 約{gp*0.03/R*m[0]/m[2]/cps:.0f}円）")
P(f"同じ 3% でも クリック1回 81円（11/1〜24）なら倍率 約{n*GM/m[0]*(m[0]/m[2])/81:.2f}・72円（7月）なら 約{n*GM/m[0]*(m[0]/m[2])/72:.2f}")
P(''); P('■ 1日ごとの「来訪×3%」との比べ（Shopify・終日。12/16 は 20:44 まで）')
dd = {r['day']: r for r in S['d']['tableData']['rows']}; oo = {r['day']: int(r['orders']) for r in S['od']['tableData']['rows']}
for d in sorted(dd):
    s2 = int(dd[d]['sessions']); e = s2 * 0.03; w = 2 * math.sqrt(e)
    P(f"{d[5:]}｜来訪 {s2}｜見込み {e:.0f}（{e-w:.0f}〜{e+w:.0f}）｜注文 {oo[d]}（{oo[d]/s2:.2%}）")
P(''); P('■ 故障の印4つ')
card = [x for x in L['orders']['nodes'] if 'shopify_payments' in x['paymentGatewayNames']]
jst = lambda t: (datetime.datetime.strptime(t, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)).strftime('%H:%M')
P(f"① カード: 17時以降の注文 {len(L['orders']['nodes'])}件のうちカード {len(card)}件（{', '.join(sorted(jst(x['createdAt']) for x in card))}）→ 当たらない")
P(f"② 着いた数÷クリック: 0〜20時台 {m[3]/m[2]:.2f}（0.8 未満なら印）→ 当たらない")
lo = min((meta[h][0], h) for h in range(6, 21))
P(f"③ 広告費がほぼ0の時間: 6〜20時台のいちばん少ない時間 {lo[1]}時台 {lo[0]:,.0f}円（20時台は途中）→ 当たらない")
P('④ 13時以降・着いたページ別（来訪｜カート｜購入）')
bad = False
for r in L['lp']['tableData']['rows'][:8]:
    P(f"   {r['landing_page_path'][:60]}｜{r['sessions']}｜{r['sessions_with_cart_additions']}｜{r['sessions_that_completed_checkout']}")
    if int(r['sessions']) >= 100 and int(r['sessions_with_cart_additions']) == 0: bad = True
P('   → ' + ('当たる' if bad else '来訪100以上でカート0のページは無い＝当たらない'))
open('today_h20_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
