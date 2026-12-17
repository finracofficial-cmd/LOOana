# 12/17 22時 ユーザー「なんでこんな日ブレするの？metaはなんでうれるひとにだしてくんないの」
# 広告セットごとの直近7日（12/10〜12/16）の Meta 計上の購入数と広告費（daily_ad_video.csv）
import csv, collections
S = collections.defaultdict(lambda: [0.0, 0.0, 0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv')):
    if '2026-12-10' <= r['date'] <= '2026-12-16':
        k = (r['campaign'], r['adset'])
        S[k][0] += float(r['cost'] or 0); S[k][1] += float(r['purchases'] or 0); S[k][2] += 1
rows = sorted(S.items(), key=lambda x: -x[1][0])
out = ['広告セット｜7日の広告費｜Meta 計上の購入（7日）']
tot_c = tot_p = 0; n50 = 0
for (c, a), (cost, p, _) in rows:
    if cost < 1000: continue
    tot_c += cost; tot_p += p; n50 += p >= 50
    out.append(f"{c} / {a}｜{cost:,.0f}｜{p:.0f}")
out.append(f"合計 {tot_c:,.0f}・購入 {tot_p:.0f}・7日に50件以上の広告セット {n50}")
open('scripts/daily/ic1217/learnsig/learnsig_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
