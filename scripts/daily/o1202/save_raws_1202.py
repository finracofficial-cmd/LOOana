# -*- coding: utf-8 -*-
"""12/03 00時台の取得結果を会話の記録からそのまま保存する（extract.py を順に呼ぶ）"""
import subprocess, sys
Q = '{"query"'; S = '{"success"'; G = '{"data"'
PAIRS = [
 ('GROUP BY product_title SINCE 2026-12-02 UNTIL 2026-12-02 ORDER BY gross_sales DESC LIMIT 60', 'sales_1202_raw.json', Q),
 ('returns, orders SINCE 2026-12-02 UNTIL 2026-12-02', 'store_1202_raw.json', Q),
 ('GROUP BY product_title, product_variant_title SINCE 2026-12-02 UNTIL 2026-12-02', 'var_1202_raw.json', Q),
 ('completed_checkout SINCE 2026-12-02 UNTIL 2026-12-02","columns"', 'sess_1202_raw.json', Q),
 ('GROUP BY referrer_source SINCE 2026-12-02 UNTIL 2026-12-02', 'sess_source_1202_raw.json', Q),
 ('discounts GROUP BY hour_of_day SINCE 2026-12-02 UNTIL 2026-12-02', 'hourly_sales_1202_raw.json', Q),
 ('completed_checkout GROUP BY hour_of_day SINCE 2026-12-02 UNTIL 2026-12-02', 'hourly_sess_1202_raw.json', Q),
 ('GROUP BY product_title, day SINCE 2026-12-01 UNTIL 2026-12-02', 'orders_by_product_1201_1202_raw.json', Q),
 ('GROUP BY product_id SINCE 2026-11-26 UNTIL 2026-12-02', 'orders_7d_1126_1202_raw.json', Q),
 ('GROUP BY order_id SINCE 2026-12-02 UNTIL 2026-12-02', 'multi_orders_1202_raw.json', Q),
 ('GROUP BY landing_page_path SINCE 2026-12-02 UNTIL 2026-12-02 ORDER BY sessions DESC LIMIT 25', 'lp_1202_raw.json', Q),
 ('GROUP BY landing_page_path SINCE 2026-11-25 UNTIL 2026-12-01', 'lp_1125_1201_raw.json', Q),
 ('3eb1c54c2a40e63ce88693e4b8a5814976aae33b667712d6f1ae1ffe9bc7e4e9', 'meta_ad_1201_raw.json', S),
 ('15c5a057fb3f602baa2db312b7fca3450611b0b2a79966b089a7755793b2c87b', 'meta_ad_1202_raw.json', S),
 ('f5eeed8a58156fd7ff0e99d0d212ebe788e26e4f39948db5bca4f12b9d3ad4e5', 'meta_hourly_1202_raw.json', S),
 ('84e083b0a1833b25e3bb4969e99f7eeb0d4b2fb783f5388c90bcc65b82e504a6', 'budgets_1203_raw.json', S),
 ('58062f67eec5298feaf320e1bc2572a91c82d6021db31e906d23f2f6355620eb', 'meta_camp_7d_1126_1202_raw.json', S),
 ('aaqJMXrjF9adQdaKdFueU6E6mbHVzuT5', 'campaigns_enabled_1203_raw.json', S),
 ('VWEgw3GpMWayrxeE6aRrmz6zwyciugHP', 'meta_history_1202utc_0003_raw.json', S),
 ('"b7":{"count":13,"precision":"EXACT"},"b8":{"count":1', 'bands_vip_1202_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
