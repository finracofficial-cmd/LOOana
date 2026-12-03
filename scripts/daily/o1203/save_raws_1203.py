# -*- coding: utf-8 -*-
"""12/04 00時台の取得結果を会話の記録からそのまま保存する（extract.py を順に呼ぶ）"""
import subprocess, sys
Q = '{"query"'; S = '{"success"'; G = '{"data"'
PAIRS = [
 ('GROUP BY product_title SINCE 2026-12-03 UNTIL 2026-12-03 ORDER BY gross_sales DESC LIMIT 60', 'sales_1203_raw.json', Q),
 ('returns, orders SINCE 2026-12-03 UNTIL 2026-12-03', 'store_1203_raw.json', Q),
 ('GROUP BY product_title, product_variant_title SINCE 2026-12-03 UNTIL 2026-12-03', 'var_1203_raw.json', Q),
 ('completed_checkout SINCE 2026-12-03 UNTIL 2026-12-03","columns"', 'sess_1203_raw.json', Q),
 ('GROUP BY referrer_source SINCE 2026-12-03 UNTIL 2026-12-03', 'sess_source_1203_raw.json', Q),
 ('discounts GROUP BY hour_of_day SINCE 2026-12-03 UNTIL 2026-12-03', 'hourly_sales_1203_raw.json', Q),
 ('completed_checkout GROUP BY hour_of_day SINCE 2026-12-03 UNTIL 2026-12-03', 'hourly_sess_1203_raw.json', Q),
 ('GROUP BY product_title, day SINCE 2026-12-02 UNTIL 2026-12-03', 'orders_by_product_1202_1203_raw.json', Q),
 ('GROUP BY product_id SINCE 2026-11-27 UNTIL 2026-12-03', 'orders_7d_1127_1203_raw.json', Q),
 ('GROUP BY order_id SINCE 2026-12-03 UNTIL 2026-12-03', 'multi_orders_1203_raw.json', Q),
 ('GROUP BY landing_page_path SINCE 2026-12-03 UNTIL 2026-12-03 ORDER BY sessions DESC LIMIT 25', 'lp_1203_raw.json', Q),
 ('GROUP BY landing_page_path SINCE 2026-11-26 UNTIL 2026-12-02', 'lp_1126_1202_raw.json', Q),
 ('a81339e2adff447f38ff2e17fdf6426db85e9320cd3fc3d0b4d04a0120a96263', 'meta_ad_1202_raw.json', S),
 ('9f7e0f1b3055b8660fc3713d31c27cef57aab357a4f6c856a800e6499555cd02', 'meta_ad_1203_raw.json', S),
 ('1dfb129f3c58d1ce7880be702ea6fcb323145a4872c1a291aef205146b3192fa', 'meta_hourly_1203_raw.json', S),
 ('740cbf557c6bac1550c31088967ae56407b9dd080f87b45b27e78761085e8516', 'budgets_1204_raw.json', S),
 ('514d05f59a313adb4b9d287eac1d276e9a43b7e607ba8c5ef58f89d446561e4e', 'meta_camp_7d_1127_1203_raw.json', S),
 ('UvYReMfDhQfrxgMCPPhnpCLWkASeRTw2', 'campaigns_enabled_1204_raw.json', S),
 ('p4RhDF2fh2CxSYwuafaJwWw5XkvRzZNK', 'meta_history_1203utc_0010_raw.json', S),
 ('"b7":{"count":11,"precision":"EXACT"},"b8":{"count":3', 'bands_vip_1203_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
