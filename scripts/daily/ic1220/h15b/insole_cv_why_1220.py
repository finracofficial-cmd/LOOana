# 12/20 15時台 ユーザー「インソールはなんとかしなきゃじゃない？何か打ち手はないの？合理的に」「クリアビューはどうすればいいのさ」
# ①快適マジックインソール v4-2 の広告C が高い理由を、同じ年代×性別・同じ配置の中で広告B と比べる
# ②クリアビューレインガードフィルム v2 コピーと古い広告セットを、来訪→カート→注文で並べる
# ③ナノガラス脱毛パッドの2本の通算・直近7日
import csv, json, collections, math
R = '/home/user/LOOana/data/daily/'
def rows(f):
    return [[('' if v == 'null' else v) for v in next(csv.reader([l.strip()]))] for l in json.load(open(f))['data']['data'].splitlines()[1:]]
AG = rows('meta_agegender_1213_1220_raw.json'); PL = rows('meta_place_1213_1220_raw.json')
out = []
def within(a, b, data, key):
    # b の区分ごとの見せる値段を a の表示の割合で並べ直す（同じ相手にそろえた比）
    A = collections.defaultdict(lambda: [0.0, 0.0, 0.0]); B = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for x in data:
        k = key(x)
        if x[0] == a: A[k][0] += float(x[-4] or 0); A[k][1] += float(x[-3] or 0); A[k][2] += float(x[-2] or 0)
        if x[0] == b: B[k][0] += float(x[-4] or 0); B[k][1] += float(x[-3] or 0); B[k][2] += float(x[-2] or 0)
    ca = sum(v[0] for v in A.values()); ia = sum(v[1] for v in A.values()); ka = sum(v[2] for v in A.values())
    cb = sum(v[0] for v in B.values()); ib = sum(v[1] for v in B.values()); kb = sum(v[2] for v in B.values())
    # a の表示の組み合わせで b の値段を当てたらいくらか
    exp_cost = sum(A[k][1] * (B[k][0] / B[k][1]) for k in A if k in B and B[k][1] > 0)
    imp_cov = sum(A[k][1] for k in A if k in B and B[k][1] > 0)
    exp_clk = sum(A[k][1] * (B[k][2] / B[k][1]) for k in A if k in B and B[k][1] > 0)
    return ca, ia, ka, cb, ib, kb, exp_cost / imp_cov * 1000, exp_clk / imp_cov
B_, C_ = '52592594340212', '52593663466412'
for lab, data, key in (('年代×性別', AG, lambda x: (x[1], x[2])), ('配置', PL, lambda x: (x[1], x[2]))):
    ca, ia, ka, cb, ib, kb, cpm_b_as_a, ctr_b_as_a = within(C_, B_, data, key)
    out.append(f'■ 快適マジックインソール v4-2 広告C ↔ 広告B（12/13〜12/20 15時台・{lab}をそろえた比）')
    out.append(f'  広告C 広告費 {ca:,.0f}・表示 {ia:,.0f}・クリック {ka:,.0f}｜1,000回 {ca/ia*1000:,.0f}円・クリック率 {ka/ia:.2%}・1人 {ca/ka:,.0f}円')
    out.append(f'  広告B 広告費 {cb:,.0f}・表示 {ib:,.0f}・クリック {kb:,.0f}｜1,000回 {cb/ib*1000:,.0f}円・クリック率 {kb/ib:.2%}・1人 {cb/kb:,.0f}円')
    out.append(f'  広告B を広告C と同じ相手に出したら: 1,000回 {cpm_b_as_a:,.0f}円・クリック率 {ctr_b_as_a:.2%}')
    out.append(f'  ＝ 相手の分 ×{cpm_b_as_a/(cb/ib*1000):.2f}・同じ相手の中の値段 ×{(ca/ia*1000)/cpm_b_as_a:.2f}・同じ相手の中の押す割合 ×{(ka/ia)/ctr_b_as_a:.2f}')
# 3秒まで見た割合（日ごと）
vid = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
for r in csv.DictReader(open(R + 'daily_ad_video.csv', encoding='utf-8')):
    if r['ad_id'] in (B_, C_) and r['date'] >= '2026-12-13':
        v = vid[(r['ad_id'], r['date'])]; v[0] += float(r['cost'] or 0); v[1] += float(r['imp'] or 0); v[2] += float(r['link_clicks'] or 0); v[3] += float(r['video_3s'] or 0)
for l in json.load(open('meta_ads_today_1542_raw.json'))['data']['data'].splitlines()[1:]:
    x = [('' if v == 'null' else v) for v in next(csv.reader([l.strip()]))]
    if x[4] in (B_, C_): vid[(x[4], '2026-12-20')] = [float(x[5]), float(x[6] or 0), float(x[7] or 0), float(x[11] or 0)]
out.append('  日ごと（広告｜表示｜3秒まで見た割合｜見た人が押す｜1,000回の値段｜1人呼ぶ値段）')
for (a, d) in sorted(vid, key=lambda t: (t[1], t[0])):
    c, i, k, v = vid[(a, d)]
    if i < 30: continue
    out.append(f"   {d[5:]} {'B' if a == B_ else 'C'}｜{i:,.0f}｜{v/i:.1%}｜{(k/v if v else 0):.1%}｜{c/i*1000:,.0f}円｜{(c/k if k else 0):,.0f}円")
# 広告B の通算と、粗利から見た線
S = json.load(open('shop_utm_1120_1220_raw.json'))['data']
utm = collections.defaultdict(lambda: [0, 0.0, 0.0, 0])
for r in csv.DictReader(open(R + 'daily_utm_content.csv', encoding='utf-8')):
    if r['date'] >= '2026-12-13':
        u = utm[r['utm_content']]; u[0] += int(r['orders']); u[1] += float(r['gross']); u[2] += float(r['disc']); u[3] += int(r['items'])
for r in S['o']['tableData']['rows']:
    u = utm[r['order_utm_content']]; u[0] += int(r['orders']); u[1] += float(r['gross_sales']); u[2] += float(r['discounts']); u[3] += int(r['net_items_sold'])
ses = collections.defaultdict(lambda: [0, 0, 0])
for r in S['s']['tableData']['rows']:
    if r['day'] >= '2026-12-13':
        s = ses[r['utm_content']]; s[0] += int(r['sessions']); s[1] += int(r['sessions_with_cart_additions']); s[2] += int(r['sessions_that_completed_checkout'])
def adsum(ad, d0, d1):
    c = k = 0.0
    for (a, d), v in vid.items():
        if a == ad and d0 <= d <= d1: c += v[0]; k += v[2]
    return c, k
cB, kB = adsum(B_, '2026-12-13', '2026-12-20'); o, g, dc, it = utm[B_]
gpB = g - dc - it * 677
out.append(f'  広告B 通算（12/13〜今日）広告費 {cB:,.0f}・{kB:.0f}クリック・1人 {cB/kB:,.0f}円｜印つき {o}注文 {it}個・来た1人から残る粗利 {gpB/kB:,.0f}円 → 1.25 に要る1人呼ぶ値段 {gpB/kB/1.25:,.0f}円以下・1.5 に {gpB/kB/1.5:,.0f}円以下')
out.append(f'  来訪→カート→決済完了（12/13〜今日・印つき）: B {ses[B_][1]}/{ses[B_][0]}＝{ses[B_][1]/ses[B_][0]:.1%}→{ses[B_][2]}／C {ses[C_][1]}/{ses[C_][0]}→{ses[C_][2]}')
# クリアビュー
OLD, NEW = '52587770019812', '52593672799012'
ses2 = collections.defaultdict(lambda: [0, 0, 0])
for r in S['s']['tableData']['rows']:
    if r['utm_content'] in (OLD, NEW):
        per = 'new' if r['utm_content'] == NEW else ('old_13_18' if '2026-12-13' <= r['day'] <= '2026-12-18' else ('old_1123_1212' if r['day'] <= '2026-12-12' else 'x'))
        s = ses2[per]; s[0] += int(r['sessions']); s[1] += int(r['sessions_with_cart_additions']); s[2] += int(r['sessions_that_completed_checkout'])
out.append('')
out.append('■ クリアビューレインガードフィルム v2（印つきの来訪 → カート → 決済完了）')
for per, lab in (('old_1123_1212', '古い広告B 11/23〜12/12'), ('old_13_18', '古い広告B 12/13〜12/18'), ('new', 'コピー 12/19〜今日')):
    s = ses2[per]
    out.append(f'  {lab}: 来訪 {s[0]}・カート {s[1]}（{s[1]/s[0]:.1%}）・決済完了 {s[2]}（来た100人 {s[2]/s[0]*100:.2f}件）')
s_old = ses2['old_13_18']; s_new = ses2['new']
p = s_old[2] / s_old[0]; e = s_new[0] * p
pk = sum(math.exp(-e) * e ** k / math.factorial(k) for k in range(s_new[2] + 1))
out.append(f'  コピーが古い広告（12/13〜18）の割合で買われていたら 決済完了 {e:.1f}件 → 実際 {s_new[2]}件以下になる確率 {pk:.0%}')
for lab, data, key in (('年代×性別', AG, lambda x: (x[1], x[2])), ('配置', PL, lambda x: (x[1], x[2]))):
    ca, ia, ka, cb, ib, kb, cpm_b_as_a, ctr_b_as_a = within(NEW, OLD, data, key)
    out.append(f'  コピー ↔ 古い広告B（{lab}をそろえた比）: 1,000回 {ca/ia*1000:,.0f} ↔ {cb/ib*1000:,.0f}円 ＝ 相手の分 ×{cpm_b_as_a/(cb/ib*1000):.2f}・同じ相手の中 ×{(ca/ia*1000)/cpm_b_as_a:.2f}｜押す割合 同じ相手の中 ×{(ka/ia)/ctr_b_as_a:.2f}')
# 古い広告B の粗利の線
c_old = sum(v for v in [5994 + 0]) if False else None
out.append('')
# ナノの2本 通算・直近7日
for ad, nm in (('6982375685008', 'ナノガラス脱毛パッド２ 広告A'), ('52591064841012', 'ナノガラス脱毛パッド２冬テスト')):
    for d0, d1, lab in (('2026-12-06', '2026-12-19', '12/06〜12/19'), ('2026-12-13', '2026-12-19', '直近7日 12/13〜19')):
        c = k = 0.0
        for r in csv.DictReader(open(R + 'daily_ad_video.csv', encoding='utf-8')):
            if r['ad_id'] == ad and d0 <= r['date'] <= d1: c += float(r['cost'] or 0); k += float(r['link_clicks'] or 0)
        o = g = dc = it = 0
        for r in csv.DictReader(open(R + 'daily_utm_content.csv', encoding='utf-8')):
            if r['utm_content'] == ad and d0 <= r['date'] <= d1: o += int(r['orders']); g += float(r['gross']); dc += float(r['disc']); it += int(r['items'])
        gp = g - dc - it * 752
        out.append(f'■ {nm} {lab}: 広告費 {c:,.0f}・1人 {c/k:,.0f}円・印つき {o}注文 {it}個・来た100人 {o/k*100:.2f}件・残る粗利 {gp/k:,.0f}円・粗利÷広告費 {gp/c:.2f}')
open('insole_cv_why_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
