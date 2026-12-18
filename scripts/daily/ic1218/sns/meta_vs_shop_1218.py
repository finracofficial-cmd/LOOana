# 12/18 21時台: Meta の購入の数え方の変更（端末側でも数える・11/12 から初期設定でオン＝外の記事）が LOOTY に出ているか。
# Meta が数えた購入（daily_ad_video.csv）÷ Shopify の注文（daily_utm_content.csv・印なしも含む全注文）を週ごとに並べる。daily_utm_content は 10/30 からなので 11/01 の週から。
import csv, collections, datetime
mp = collections.Counter(); so = collections.Counter()
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] >= '2026-11-01': mp[r['date']] += float(r['purchases'] or 0)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['date'] >= '2026-11-01': so[r['date']] += int(float(r['orders'] or 0))
W = collections.defaultdict(lambda: [0, 0])
for d in set(mp) | set(so):
    if d > '2026-12-17': continue
    dt = datetime.date.fromisoformat(d); s = (dt - datetime.timedelta(days=(dt.weekday() + 1) % 7)).isoformat()
    W[s][0] += mp[d]; W[s][1] += so[d]
out = ['週（日曜はじまり）｜Meta が数えた購入｜Shopify の注文（全部）｜比']
for w in sorted(W):
    m, s = W[w]; out.append(f"{w}〜｜{int(m)}｜{s}｜{m/s:.2f}")
open('meta_vs_shop_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
