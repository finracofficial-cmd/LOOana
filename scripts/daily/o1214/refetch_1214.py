# -*- coding: utf-8 -*-
"""12/15 08:30 の取り直し: 12/14 は Meta の障害で 00時台の取得に 13時以降の広告費が入っていなかった。
08:30 に取り直した Meta の結果（広告ごと・時間別・キャンペーン別7日・変更履歴）を会話の記録からそのまま取り出し、同じ名前のファイルを置き換える。数字は写していない"""
import json, subprocess, csv, io
S = '{"success"'
PAIRS = [('ae85d21295bbe8e3b4af4244756c2da2c08b35619a92690e7040faef7d4d42b9', 'meta_adv_1214_raw.json'),
         ('f5fe8ca2a6ba5ed1c4adf44d817057ceeb4ceb4634152ed7375a5225c594b05c', 'meta_hourly_1214_raw.json'),
         ('cbb4440209deb55c82b43e75f32e6fbcf886a416d3db9b2515cc949a109734b2', 'meta_camp_7d_1208_1214_raw.json'),   # 同じ問い合わせの番号なので、いちばん新しい結果が入る
         ('9RwafCRwsvTntS_Qumyazs95MN6MFKuk', 'meta_history_1214utc_0830_raw.json')]
for k, f in PAIRS: subprocess.run(['python3', 'extract.py', k, f, S], check=True)
# 時間別が埋まったか（13時以降に広告費がある時間）
t = json.load(open('meta_hourly_1214_raw.json'))['data']['data'].split('\n')[1:]
late = [l for l in t if l.strip() and int(l.strip()[1:3]) >= 13 and l.split(',')[1] not in ('null', '0')]
assert len(late) >= 10, '13時以降がまだ空'
# 広告ごと: もとの10列の meta_ad_1214 を作り直す
o = json.load(open('meta_adv_1214_raw.json', encoding='utf-8')); t = o['data']['data'].split('\n')
head = t[0][t[0].index('{') + 1:t[0].index('}')].split(',')
assert head == ['date', 'adcampaign_name', 'adset_name', 'ad_name', 'ad_id', 'cost', 'impressions', 'link_clicks', 'landing_page_views', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase', 'action_video_view'], head
keep = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10]; out = [t[0][:t[0].index('{') + 1] + ','.join(head[i] for i in keep) + '}:']
for l in t[1:]:
    if not l.strip(): continue
    c = next(csv.reader(io.StringIO(l.strip()))); assert len(c) == 12 and not any(',' in x for x in c), c
    out.append('  ' + ','.join(c[i] for i in keep))
o2 = json.loads(json.dumps(o)); o2['data']['data'] = '\n'.join(out); o2['data']['requested_field_ids'] = [head[i] for i in keep]
o2['note'] = 'meta_adv_1214_raw.json から ad_id と action_video_view の列を除いたもの（列の位置をこれまでと同じにするため）。12/15 08:30 の取り直し'
json.dump(o2, open('meta_ad_1214_raw.json', 'w', encoding='utf-8'), ensure_ascii=False); print('meta_ad_1214_raw.json', len(out) - 1, '行')
# 変更履歴: 操作した人の名前・メールは「ユーザー」に置き換える
h = json.load(open('meta_history_1214utc_0830_raw.json', encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open('meta_history_1214utc_0830_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
print('history names ok', len(h['data']['data']['results']['platform_change_list']))
