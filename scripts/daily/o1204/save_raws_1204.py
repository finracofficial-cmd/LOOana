# -*- coding: utf-8 -*-
"""12/05 02時台の取得結果を会話の記録からそのまま保存する（extract.py を順に呼ぶ）"""
import subprocess, sys
Q = '{"query"'; S = '{"success"'; G = '{"data"'
PAIRS = [
 ('GROUP BY product_title SINCE 2026-12-04 UNTIL 2026-12-04 ORDER BY gross_sales DESC LIMIT 60', 'sales_1204_raw.json', Q),
 ('returns, orders SINCE 2026-12-04 UNTIL 2026-12-04', 'store_1204_raw.json', Q),
 ('GROUP BY product_title, product_variant_title SINCE 2026-12-04 UNTIL 2026-12-04', 'var_1204_raw.json', Q),
 ('completed_checkout SINCE 2026-12-04 UNTIL 2026-12-04","columns"', 'sess_1204_raw.json', Q),
 ('GROUP BY referrer_source SINCE 2026-12-04 UNTIL 2026-12-04', 'sess_source_1204_raw.json', Q),
 ('discounts GROUP BY hour_of_day SINCE 2026-12-04 UNTIL 2026-12-04', 'hourly_sales_1204_raw.json', Q),
 ('completed_checkout GROUP BY hour_of_day SINCE 2026-12-04 UNTIL 2026-12-04', 'hourly_sess_1204_raw.json', Q),
 ('GROUP BY product_title, day SINCE 2026-12-03 UNTIL 2026-12-04', 'orders_by_product_1203_1204_raw.json', Q),
 ('GROUP BY product_id SINCE 2026-11-28 UNTIL 2026-12-04', 'orders_7d_1128_1204_raw.json', Q),
 ('GROUP BY order_id SINCE 2026-12-04 UNTIL 2026-12-04', 'multi_orders_1204_raw.json', Q),
 ('GROUP BY landing_page_path SINCE 2026-12-04 UNTIL 2026-12-04 ORDER BY sessions DESC LIMIT 25', 'lp_1204_raw.json', Q),
 ('GROUP BY landing_page_path SINCE 2026-11-27 UNTIL 2026-12-03', 'lp_1127_1203_raw.json', Q),
 ('9f7e0f1b3055b8660fc3713d31c27cef57aab357a4f6c856a800e6499555cd02', 'meta_ad_1203_raw.json', S),
 ('e68e1c0af8161faa62f4656cc6ec1670fd2dff08aeb15ae7501ba7d0c1808af6', 'meta_ad_1204_raw.json', S),
 ('39f590e56aaced4057e89d3d12d399d0bb4698e683810b3441c0b4d40987b557', 'meta_hourly_1204_raw.json', S),
 ('ef1d1f378c01b99c58a2368d7858871ba44ad56f3d9c32f23e2baa682d6b9f12', 'budgets_1205_raw.json', S),
 ('35ef1fd1396a1a889624a42e40576e44e4dedbae341002f836d93d8fea147e13', 'meta_camp_7d_1128_1204_raw.json', S),
 ('z3TBNaqVTxeqgvYwbGLyd6HXgpUNALAN', 'campaigns_enabled_1205_raw.json', S),
 ('EDCq6Erp7bRSRRbTW6u3G_qPsCi8QZun', 'meta_history_1204utc_0210_raw.json', S),
 ('"b7":{"count":16,"precision":"EXACT"},"b8":{"count":6', 'bands_vip_1204_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
