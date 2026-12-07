# -*- coding: utf-8 -*-
"""12/08 00:4x ユーザー「広告 Meta だけだけど、他の媒体でやって儲かる可能性は？」
Shopify の数字は shop_sources_raw.json（u＝2026/1/1〜12/7 の utm 別・r＝11/08〜12/07 の入口別来訪・s＝同期間の入口別注文）から読む。
総務省の利用率は「令和6年度情報通信メディアの利用時間と情報行動に関する調査報告書」表5-1-1（p.80）からの転記（https://www.soumu.go.jp/main_content/001017160.pdf）"""
import json
S = json.load(open('shop_sources_raw.json'))['data']
print('① 2026/1/1〜12/7 の広告の印（utm）別: 来訪・カート・購入')
for r in S['u']['tableData']['rows'][:13]:
    print(f"  {r['utm_source']}/{r['utm_medium']}: {int(r['sessions']):,}・{r['sessions_with_cart_additions']}・{r['sessions_that_completed_checkout']}")
print('② 11/08〜12/07 の入口別: 来訪・購入・買う率')
for r in S['r']['tableData']['rows'][:9]:
    s, c = int(r['sessions']), int(r['sessions_that_completed_checkout']); print(f"  {r['referrer_source']}/{r['referrer_name']}: {s:,}・{c}・{c/s:.1%}")
print('③ 同期間の入口別の注文: ', '｜'.join(f"{r['order_referrer_source']}/{r['order_referrer_name']} {r['orders']}件 {int(r['gross_sales']):,}円" for r in S['s']['tableData']['rows'][:6]))
SOUMU = {'LINE': (94.8, 94.5, 91.1, 71.8), 'YouTube': (91.8, 83.0, 71.2, 43.3), 'Instagram': (67.0, 52.7, 34.7, 10.4), 'Facebook': (38.6, 32.1, 26.6, 8.1), 'TikTok': (39.9, 25.5, 18.8, 8.7), 'X': (48.7, 43.6, 22.1, 8.1)}
print('④ 総務省 令和6年度 利用率（40代・50代・60代・70代）［転記］')
for k, v in SOUMU.items(): print(f'  {k}: ' + '・'.join(f'{x}%' for x in v))
