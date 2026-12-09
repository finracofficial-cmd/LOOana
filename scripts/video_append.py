# -*- coding: utf-8 -*-
"""広告ごと・日ごとの動画の数字を data/daily/daily_ad_video.csv に入れる（2026-12-10 ユーザー「2と3の検証はプロセスにいれようか」）。

使い方:
  python3 scripts/video_append.py <data_query の結果を保存した raw json> [...]
raw に入っている日付の行は、いったん全部消してから入れ直す（何回走らせても同じ結果になる）。
raw の列は field ID の名前で探す。必要なのは
  date, adcampaign_name, adset_name, ad_name, ad_id, cost, impressions, link_clicks（action_link_click）,
  action_video_view（3秒まで見た）, offsite_conversions_fb_pixel_purchase
（毎朝の広告ごとの取得 meta_ad_<日付> に ad_id と action_video_view を足して取る）。"""
import csv, io, json, sys
R = __file__.rsplit('/scripts/', 1)[0] + '/'
F = R + 'data/daily/daily_ad_video.csv'
COLS = ['date', 'campaign', 'adset', 'ad', 'ad_id', 'cost', 'imp', 'link_clicks', 'video_3s', 'purchases']
SRC = {'date': 'date', 'campaign': 'adcampaign_name', 'adset': 'adset_name', 'ad': 'ad_name', 'ad_id': 'ad_id', 'cost': 'cost',
       'imp': 'impressions', 'link_clicks': ('link_clicks', 'action_link_click'), 'video_3s': 'action_video_view',
       'purchases': 'offsite_conversions_fb_pixel_purchase'}
num = lambda x: '0' if x in ('null', '') else (str(round(float(x))) if '.' in x else x)
new = []
for f in sys.argv[1:]:
    d = json.load(open(f, encoding='utf-8'))['data']
    lines = d['data'].split('\n')
    head = lines[0][lines[0].index('{') + 1:lines[0].index('}')].split(',')
    idx = {}
    for k, s in SRC.items():
        for n in (s if isinstance(s, tuple) else (s,)):
            if n in head: idx[k] = head.index(n)
        assert k in idx, f'{f}: 列 {s} がない（{head}）'
    for l in lines[1:]:
        if not l.strip(): continue
        c = next(csv.reader(io.StringIO(l.strip())))
        r = {k: c[i].strip().strip('"') for k, i in idx.items()}
        for k in ('cost', 'imp', 'link_clicks', 'video_3s', 'purchases'): r[k] = num(r[k])
        if r['imp'] == '0' and r['cost'] == '0': continue
        new.append(r)
dates = {r['date'] for r in new}
old = []
try:
    old = [r for r in csv.DictReader(open(F, encoding='utf-8')) if r['date'] not in dates]
except FileNotFoundError:
    pass
rows = sorted(old + new, key=lambda r: (r['date'], r['campaign'], r['adset'], r['ad'], r['ad_id']))
keys = [(r['date'], r['ad_id']) for r in rows]
assert len(keys) == len(set(keys)), '同じ日・同じ広告が2行ある'
w = csv.DictWriter(open(F, 'w', encoding='utf-8', newline=''), COLS); w.writeheader(); w.writerows(rows)
print(f'{F}: {len(new)} 行を入れた（{min(dates) if dates else "-"}〜{max(dates) if dates else "-"}）・全 {len(rows)} 行')
