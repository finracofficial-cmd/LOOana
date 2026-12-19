# 12/19 11時台 ユーザー「他の昨日出したこうこくはやすいの？」
# 12/18 夜〜12/19 0時に出した4本を、今日（0時〜11時台・meta_ad_1217_1219_raw.json）の同じ広告セットの元の広告・今日の全広告と並べる
import json, csv, collections, math
M = json.load(open('meta_ad_1217_1219_raw.json'))['data']['data'].splitlines()[1:]
S = json.load(open('shop_1217_1219_raw.json'))['data']
num = lambda x: 0 if x in ('null', '', None) else float(x)
T = {}
tot = [0.0]*4
for l in M:
    p = [x.strip('"') for x in next(csv.reader([l.strip()]))]
    if p[0] != '2026-12-19': continue
    v = [num(x) for x in p[5:9]]
    T[p[4]] = (p[2], p[3], v)
    for i in range(4): tot[i] += v[i]
sess = collections.defaultdict(lambda: [0, 0, 0])
for r in S['s']['tableData']['rows']:
    if r['day'] == '2026-12-19':
        sess[r['utm_content']] = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])]
def line(lab, aid):
    a, ad, (c, i, k, v) = T[aid]
    s = sess.get(aid, [0, 0, 0])
    lo = c / max(k + 2*math.sqrt(k), 1) if k else None; hi = c / max(k - 2*math.sqrt(k), 0.5) if k else None
    return (f"  {lab}｜広告費 {c:,.0f}｜{k:.0f}クリック｜1人 {c/k:.0f}円（ぶれ {lo:.0f}〜{hi:.0f}）｜1,000回 {c/i*1000:,.0f}円｜クリック率 {k/i:.2%}｜3秒まで見た {v/i:.1%}｜見た人が押す {k/v:.1%}｜来訪 {s[0]}・カート {s[1]}・購入 {s[2]}"
            if k else f"  {lab}｜広告費 {c:,.0f}｜0クリック")
out = [f"今日（12/19 0時〜11時台）の全部の広告: 1人 {tot[0]/tot[2]:.0f}円・1,000回 {tot[0]/tot[1]*1000:,.0f}円・クリック率 {tot[2]/tot[1]:.2%}・見た人が押す {tot[2]/tot[3]:.1%}", '']
P = out.append
P('■ 伸縮ガラスクリーナー sabu 3（12/19 00:11〜）↔ 同じ商品の元の広告')
P(line('sabu 3（新しい動画）', '52593676978812')); P(line('sabu の広告A', '52574893796212')); P(line('主の広告A', '52565416390412'))
P('■ 快適マジックインソール v4-2 の広告C（12/18 23:27〜・同じ広告セット）')
P(line('広告C（新しい動画）', '52593663466412')); P(line('広告B', '52592594340212'))
P('■ 高見えレザードアポケット v2 の広告B（12/18 23:58〜・同じ広告セット）')
P(line('広告B（新しい動画）', '52593667485212')); P(line('広告A', '52592748447212'))
P('■ クリアビューレインガードフィルム v2 - コピー（12/19 0時〜・古い広告セットは 12/18 23:57 停止）')
P(line('コピーの広告B', '52593672799012'))
P('  比べる元: 古い広告セットの直近7日（12/11〜12/17）1人 166円・クリック率 3.24%（CLAUDE.md の記録）')
P('■ 参考（12/18 夕方に出した2本）')
P(line('ソーラー充電式トランクセンサーライト', '52593614127212')); P(line('油膜除去＆撥水ガラスクリーナー', '52593610209012'))
open('newads_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
