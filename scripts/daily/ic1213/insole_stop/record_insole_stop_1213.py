# -*- coding: utf-8 -*-
"""12/13 01:3x ユーザー「マジックインソールは一旦停止したつぎのcrは明日見つけてだす」の確認と記録。
入力: 同じフォルダの meta_history_1212utc_0139_raw.json（名前は「ユーザー」に置き換え済み）・
meta_insole_1212_1213_raw.json（v3・v4 の 12/12〜13・Meta）・shop_insole_v4_utm_raw.json（v4 の印つきの来訪・注文）"""
import json, datetime
D = 'scripts/daily/ic1213/insole_stop/'
J = lambda s: datetime.datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9)
H = json.load(open(D + 'meta_history_1212utc_0139_raw.json'))['data']['data']['results']['platform_change_list']
out = []
pr = lambda s='': out.append(s)
pr('■ 変更履歴（12/12 18:00 以降・日本時間）')
for r in sorted(H, key=lambda r: r['timestamp']):
    t = J(r['timestamp'])
    if t < datetime.datetime(2026, 12, 12, 18, 0): continue
    op = r['operation']
    if op in ('UPDATE_AD_SET_BUDGET', 'UPDATE_CAMPAIGN_RUN_STATUS', 'CREATE_AD_SET', 'CREATE_CAMPAIGN_GROUP'):
        cv = r['change_values']
        if op == 'UPDATE_AD_SET_BUDGET': v = f"{cv['old_value']['old_value']:,} → {cv['new_value']['new_value']:,}"
        elif op == 'UPDATE_CAMPAIGN_RUN_STATUS': v = f"{cv['old_value']} → {cv['new_value']}"
        elif op == 'CREATE_AD_SET': v = f"日予算 {cv['new_value']['new_value']:,}"
        else: v = ''
        pr(f"  {t:%m/%d %H:%M:%S} {r['campaign_name']} {op} {v}（{r['actor_name']}・{r['application_name']}）")
M = json.load(open(D + 'meta_insole_1212_1213_raw.json'))['data']['data'].splitlines()[1:]
f = lambda x: 0.0 if x.strip() in ('null', '') else float(x)
agg = {}
for line in M:
    c = line.strip().split(',')
    a = agg.setdefault(c[1], [0.0] * 6)
    for i in range(6): a[i] += f(c[2 + i])
pr(); pr('■ Meta（12/12〜12/13 の止めるまで・広告費は暫定）')
for k, (cost, imp, clk, v3s, cart, pur) in agg.items():
    pr(f"  {k}: 広告費 {cost:,.0f}・表示 {imp:,.0f}・クリック {clk:.0f}（クリック率 {clk/imp:.2%}・1人呼ぶ値段 {cost/clk:,.0f}円）"
       f"・3秒まで見た {v3s:.0f}（② {v3s/imp:.1%}・③ {clk/v3s:.1%}）・カート {cart:.0f}・購入 {pur:.0f}")
S = json.load(open(D + 'shop_insole_v4_utm_raw.json'))['data']
so = S['o']['tableData']['rows']; ss = S['s']['tableData']['rows']
sess = sum(int(r['sessions']) for r in ss); cart = sum(int(r['sessions_with_cart_additions']) for r in ss)
pr(); pr(f"■ Shopify（utm_campaign＝v4 のキャンペーン）: 来訪 {sess}・カート {cart}・注文 {sum(int(r['orders']) for r in so)}")
open(D + 'record_insole_stop_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
