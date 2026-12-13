# -*- coding: utf-8 -*-
"""12/13 ユーザー「売れている商品って初広告出していくらでCVするのか。4千円でCVしなかったらだめな気がする」。
日ごとの数字では最初に売れた時刻が分からなかった5本を、時間ごとの数字で詰める。
入力: meta_hour_*_raw.json（その日の時間ごとの広告費・Meta）・shop_hour_firstsale_raw.json（その日の時間ごとの注文・Shopify・時刻は UTC 表記）・
      data/daily/daily_ad_video.csv（出した日から前の日までの広告費）。数字は全部ファイルから読む。"""
import json, csv, datetime, collections, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ROOT = '../../../../'
SETS = [  # (キャンペーン名, Meta の時間ごとのファイル, Shopify の別名)
    ('伸縮ワックス洗車ブラシ', 'meta_hour_brush_1023_raw.json', 'brush'),
    ('ワイド水切りワイパー', 'meta_hour_wiper_1104_raw.json', 'wiper'),
    ('W固定スマホ車載ホルダー', 'meta_hour_wfix_0802_raw.json', 'wfix'),
    ('クリアビューレインガードフィルム', 'meta_hour_rain_1106_raw.json', 'rain'),
    ('2WAY防眩サンバイザー', 'meta_hour_visor_1128_raw.json', 'visor'),
]
daily = collections.defaultdict(float)
for r in csv.DictReader(open(ROOT + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    daily[(r['campaign'], r['date'])] += float(r['cost'] or 0)
shop = json.load(open('shop_hour_firstsale_raw.json', encoding='utf-8'))['data']
out = []
for camp, mf, alias in SETS:
    m = json.load(open(mf, encoding='utf-8'))['data']['data'].splitlines()[1:]
    hour = {}
    for line in m:
        p = line.strip().split(',')
        d = p[0]; h = int(p[1].strip('"')[:2]); hour[h] = float(p[3])
    F = d
    prior = sum(v for (c, dd), v in daily.items() if c == camp and dd < F)
    first_dates = sorted(dd for (c, dd), v in daily.items() if c == camp and v > 0)
    first_h = None
    for r in shop[alias]['tableData']['rows']:
        t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
        if t.strftime('%Y-%m-%d') == F and int(r['orders']) > 0:
            first_h = t.hour; break
    lo = prior + sum(v for h, v in hour.items() if h < first_h)
    hi = lo + hour.get(first_h, 0.0)
    out.append(f"{camp}: 出した日 {first_dates[0]}・最初に売れたのは {F} {first_h}時台・それまでの広告費 {lo:,.0f}〜{hi:,.0f}円")
open('firstcv_hour_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
