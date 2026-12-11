# -*- coding: utf-8 -*-
"""広告ごと（utm_content＝Meta の広告ID）・日ごとの注文を data/daily/daily_utm_content.csv に入れる（2026-12-11 ユーザー「購入割合含めて、どこから手をつけていいかわかるのを毎回レポートに」）。

使い方:
  python3 scripts/utm_append.py <graphql の結果を保存した raw json> [...]
取得の文（毎朝・前日の1日分。日付だけ書き換える）:
  FROM sales SHOW orders, gross_sales, discounts, net_items_sold GROUP BY order_utm_campaign, order_utm_content TIMESERIES day SINCE <昨日> UNTIL <昨日> LIMIT 1000
raw は shopifyqlQuery の返り（{"data":{"<別名>":{"tableData":{"rows":[...]}}}}）。別名は何でもよい。
raw に入っている日付の行は、いったん全部消してから入れ直す（何回走らせても同じ結果になる）。"""
import csv, json, sys
R = __file__.rsplit('/scripts/', 1)[0] + '/'
F = R + 'data/daily/daily_utm_content.csv'
COLS = ['date', 'utm_campaign', 'utm_content', 'orders', 'gross', 'disc', 'items']
new = []
for f in sys.argv[1:]:
    d = json.load(open(f, encoding='utf-8'))['data']
    for alias, v in d.items():
        assert not v.get('parseErrors'), (f, alias, v.get('parseErrors'))
        for r in v['tableData']['rows']:
            day = r.get('day') or r.get('date')
            assert day, (f, '日ごとの列（day）がない')
            new.append({'date': day[:10], 'utm_campaign': r['order_utm_campaign'] or '', 'utm_content': r['order_utm_content'] or '',
                        'orders': int(r['orders']), 'gross': round(float(r['gross_sales'])), 'disc': round(-float(r['discounts'])), 'items': int(r['net_items_sold'])})
dates = {r['date'] for r in new}
old = []
try:
    old = [r for r in csv.DictReader(open(F, encoding='utf-8')) if r['date'] not in dates]
except FileNotFoundError:
    pass
rows = sorted(old + new, key=lambda r: (r['date'], r['utm_campaign'], r['utm_content']))
w = csv.DictWriter(open(F, 'w', encoding='utf-8', newline=''), fieldnames=COLS); w.writeheader(); w.writerows(rows)
print(f'{F}: {len(new)} 行を入れた（{min(dates)}〜{max(dates)}）・全部で {len(rows)} 行')
