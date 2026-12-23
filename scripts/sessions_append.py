# -*- coding: utf-8 -*-
"""Shopify の来訪（日×時間）を data/daily/daily_sessions_hour.csv に入れる（同じ日は入れ直し・途中の日は入れない）。
使い方: python3 scripts/sessions_append.py <raw.json> <入れてよい最後の日>
取得: FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout
      GROUP BY day, hour_of_day SINCE <昨日> UNTIL <昨日> ORDER BY day ASC LIMIT 1000（graphql の shopifyqlQuery。別名は何でもよい）"""
import csv, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
OUT = R + 'data/daily/daily_sessions_hour.csv'
raw, last = sys.argv[1], sys.argv[2]
K = ['sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout']
D = json.load(open(raw)); D = D.get('data', D); new = {}
for v in D.values():
    if not (isinstance(v, dict) and v.get('tableData')): continue
    assert not v.get('parseErrors'), v['parseErrors']
    for r in v['tableData']['rows']:
        if 'hour_of_day' in r and 'day' in r and K[1] in r and len([k for k in r if k not in K + ['day', 'hour_of_day', 'bounce_rate']]) == 0 and r['day'] <= last:
            new[(r['day'], int(r['hour_of_day']))] = [int(r[k]) for k in K]
assert new, '入れる行がない'
days = {d for d, _ in new}; old = {}
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT)):
        if r['date'] not in days: old[(r['date'], int(r['hour']))] = [int(r[k]) for k in ('visits', 'cart', 'checkout', 'buy')]
old.update(new)
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['date', 'hour', 'visits', 'cart', 'checkout', 'buy'])
    for k in sorted(old): w.writerow([*k, *old[k]])
print(f"{len(days)}日ぶんを入れた（全部で {len({d for d, _ in old})}日・{min(d for d,_ in old)}〜{max(d for d,_ in old)}）")
