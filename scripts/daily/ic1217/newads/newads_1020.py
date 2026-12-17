# -*- coding: utf-8 -*-
"""12/17 10:20 ユーザー「昨日出した二つの広告はどうや？」
健康サンダルv2（12/16 16:31〜）・静電気ペット毛取りグローブ（12/16 22:38〜）の出してからの通算（12/17 は途中）。
入力は会話の記録から取り出した raw だけ（数字を手で写さない）。"""
import json, math, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
rows = json.load(open(D + 'meta_newads_daily_1020_raw.json'))['data']['data'].splitlines()[1:]
hr = json.load(open(D + 'meta_newads_hourly_1020_raw.json'))['data']['data'].splitlines()[1:]
S = json.load(open(D + 'shop_newads_1020_raw.json'))['data']
f = lambda x: 0.0 if x in ('null', '') else float(x)
# 止める線＝（売価−原価）×1.5（基準6）
P = {'健康サンダルv2': dict(price=4980, cost=1162, sess='v1', sales='s1', ad='52593187273012'),
     '静電気ペット毛取りグローブ': dict(price=3980, cost=582, sess='v2', sales='s2', ad='52593244358012')}
out = []; W = out.append
W('# 12/17 10:20 の取得（12/17 は途中の数字）。新しい広告のふつう（最初の14日・11/1〜12/15 の21本）: 1人呼ぶ値段 110円（99〜133円）・見た人が押す 7.7%（7.1〜8.9%）')
for name, p in P.items():
    cost = imp = clk = v3 = cart = pur = 0.0; today = [0.0, 0.0]
    for l in rows:
        c = l.strip().split(',')
        if c[1] != name: continue
        cost += f(c[3]); imp += f(c[4]); clk += f(c[5]); v3 += f(c[7]); cart += f(c[8]); pur += f(c[9])
        if c[0] == '2026-12-17': today = [f(c[3]), f(c[5])]
    gp = p['price'] - p['cost']; line = gp * 1.5
    # 直近4時間（6〜9時台）の広告費の速さ
    recent = []
    for l in hr:
        h = l.strip().split('",')[0].strip('" ')[:2]; c = l.strip().split('",')[1].split(',')
        if c[0] == name and h in ('06', '07', '08', '09'): recent.append(f(c[1]))
    pace = sum(recent) / len(recent)
    ses = car = chk = buy = 0
    for r in S[p['sess']]['tableData']['rows']:
        if r['utm_content'] != p['ad']: continue
        ses += int(r['sessions']); car += int(r['sessions_with_cart_additions']); chk += int(r['sessions_that_reached_checkout']); buy += int(r['sessions_that_completed_checkout'])
    orders = sum(int(r['orders']) for r in S[p['sales']]['tableData']['rows'])
    cpv = cost / clk; lo = cost / (clk + 2 * math.sqrt(clk)); hi = cost / max(clk - 2 * math.sqrt(clk), 1)
    W(f"■ {name}")
    W(f"広告費 {cost:,.0f}円（12/17 は {today[0]:,.0f}円・{today[1]:.0f}クリック）｜止める線 {line:,.0f}円（粗利 {gp:,}×1.5）の {cost/line:.0%}・あと {line-cost:,.0f}円")
    W(f"表示 {imp:,.0f}・クリック {clk:.0f}・1人呼ぶ値段 {cpv:,.0f}円（クリック数のぶれ ±2σ で {lo:,.0f}〜{hi:,.0f}円）・クリック率 {clk/imp:.2%}・1,000回見せる値段 {cost/imp*1000:,.0f}円")
    W(f"3秒まで見た {v3/imp:.1%}・見た人が押す {clk/v3:.1%}｜Meta のカート {cart:.0f}・購入 {pur:.0f}")
    W(f"Shopify: この広告の印つきの来訪 {ses}・カート {car}・決済画面 {chk}・購入 {buy}｜この商品の注文（12/16〜17・入口を問わず）{orders}件")
    for rt in (1.25, 1.5, 1.94):
        e = cost * rt / gp
        W(f"  本当の倍率が {rt} の商品なら、ここまでの注文の見込み {e:.2f}件 → 0件の確率 {math.exp(-e):.0%}")
    W(f"  いまの1人呼ぶ値段で倍率 1.25 に要る買われ方: 来た {gp/(cpv*1.25):.0f}人に1個（{cpv*1.25/gp:.1%}）｜ぶれの下の端 {lo:,.0f}円でも 来た {gp/(lo*1.25):.0f}人に1個（{lo*1.25/gp:.1%}）")
    W(f"  6〜9時台の広告費の速さ {pace:,.0f}円/時 → 線まで あと約 {(line-cost)/pace:.1f}時間")
    W('')
open(D + 'newads_1020.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
