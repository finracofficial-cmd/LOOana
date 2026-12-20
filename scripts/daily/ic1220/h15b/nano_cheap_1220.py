# 12/20 15時台 ユーザー「ナノガラスはよぶ値段安すぎて買う割合が少ないのねー。広告毎のパフォーマンスを踏まえた評価は？でも昨日は良かったよね？日ブレすごいね？」
# ナノガラス脱毛パッド２ 広告A（6982375685008）と冬テスト（52591064841012）を日ごとに並べ、
# 「1人呼ぶ値段が安い日ほど買わない」が本当かを、11/20〜12/19 の終日で確かめる（今日 12/20 は 15時台の途中・参考）
import csv, json, math, statistics as st, collections
R = '/home/user/LOOana/data/daily/'
COST = 752   # ナノガラス脱毛パッドの原価（白/緑 757・黒/ピンク 740 の代表値・目安）
ADS = {'6982375685008': 'ナノガラス脱毛パッド２ 広告A', '52591064841012': 'ナノガラス脱毛パッド２冬テスト'}
meta = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])   # (ad, day) -> cost, imp, clicks, 3秒
for r in csv.DictReader(open(R + 'daily_ad_video.csv', encoding='utf-8')):
    if r['ad_id'] in ADS and '2026-11-20' <= r['date'] <= '2026-12-19':
        m = meta[(r['ad_id'], r['date'])]
        m[0] += float(r['cost'] or 0); m[1] += float(r['imp'] or 0); m[2] += float(r['link_clicks'] or 0); m[3] += float(r['video_3s'] or 0)
T = json.load(open('meta_ads_today_1542_raw.json'))['data']['data'].splitlines()[1:]
for l in T:
    x = next(csv.reader([l.strip()]))
    if x[4] in ADS:
        meta[(x[4], '2026-12-20')] = [float(x[5]), float(x[6] or 0), float(x[7] or 0), float(x[11] or 0)]
utm = collections.defaultdict(lambda: [0, 0.0, 0.0, 0])         # orders, gross, disc, items
for r in csv.DictReader(open(R + 'daily_utm_content.csv', encoding='utf-8')):
    if r['utm_content'] in ADS and r['date'] >= '2026-11-20':
        u = utm[(r['utm_content'], r['date'])]
        u[0] += int(r['orders']); u[1] += float(r['gross']); u[2] += float(r['disc']); u[3] += int(r['items'])
S = json.load(open('shop_utm_1120_1220_raw.json'))['data']
for r in S['o']['tableData']['rows']:
    if r['order_utm_content'] in ADS:
        utm[(r['order_utm_content'], r['day'])] = [int(r['orders']), float(r['gross_sales']), float(r['discounts']), int(r['net_items_sold'])]
ses = collections.defaultdict(lambda: [0, 0, 0])               # sessions, cart, completed
for r in S['s']['tableData']['rows']:
    if r['utm_content'] in ADS:
        s = ses[(r['utm_content'], r['day'])]
        s[0] += int(r['sessions']); s[1] += int(r['sessions_with_cart_additions']); s[2] += int(r['sessions_that_completed_checkout'])
out = []
def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
for ad, nm in ADS.items():
    days = sorted(d for (a, d) in meta if a == ad)
    out.append(f'■ {nm}（12/20 は 15時台の途中・計算には入れない）')
    out.append('  日｜広告費｜1人呼ぶ値段｜1,000回の値段｜クリック率｜来訪→カート｜印つきの注文・個数｜来た1人から残る粗利｜粗利÷広告費')
    rows = []
    for d in days:
        c, i, k, v = meta[(ad, d)]
        if k < 5: continue
        o, g, dc, it = utm[(ad, d)]; sv, ca, co = ses[(ad, d)]
        gp = g - dc - it * COST
        rows.append((d, c, i, k, o, gp, sv, ca))
        out.append(f"  {d[5:]}｜{c:,.0f}｜{c/k:,.0f}円｜{c/i*1000:,.0f}円｜{k/i:.2%}｜{ca}/{sv}＝{(ca/sv if sv else 0):.1%}｜{o}・{it}｜{gp/k:,.0f}円｜{gp/c:.2f}")
    full = [r for r in rows if r[0] <= '2026-12-19' and r[0] != '2026-12-14']
    if len(full) >= 8:
        cpc = [r[1] / r[3] for r in full]; opc = [r[4] / r[3] for r in full]; gpv = [r[5] / r[3] for r in full]
        crt = [r[7] / r[6] for r in full if r[6]]; cpc2 = [r[1] / r[3] for r in full if r[6]]
        rat = [r[5] / r[1] for r in full]
        out.append(f'  ── 終日 {len(full)}日（{full[0][0][5:]}〜{full[-1][0][5:]}・12/14 を除く）')
        out.append(f'  1人呼ぶ値段 ↔ 来たうち注文の割合 の相関 {corr(cpc, opc):+.2f}／↔ カートに入れる割合 {corr(cpc2, crt):+.2f}／↔ 来た1人から残る粗利 {corr(cpc, gpv):+.2f}／↔ 粗利÷広告費 {corr(cpc, rat):+.2f}')
        srt = sorted(full, key=lambda r: r[1] / r[3]); n3 = len(srt) // 3
        for lab, grp in (('安い日', srt[:n3]), ('真ん中', srt[n3:-n3]), ('高い日', srt[-n3:])):
            C = sum(r[1] for r in grp); K = sum(r[3] for r in grp); O = sum(r[4] for r in grp); G = sum(r[5] for r in grp)
            SV = sum(r[6] for r in grp); CA = sum(r[7] for r in grp)
            out.append(f'   {lab}（{len(grp)}日）1人 {C/K:,.0f}円｜来た100人の注文 {O/K*100:.2f}件｜カート {CA/SV:.1%}｜残る粗利 {G/K:,.0f}円｜粗利÷広告費 {G/C:.2f}')
        # 日ごとの注文のぶれ: 実際 ÷ 数の少なさだけ（クリック × 通算の割合）
        p = sum(r[4] for r in full) / sum(r[3] for r in full)
        exp = [r[3] * p for r in full]; obs = [r[4] for r in full]
        chi = sum((o - e) ** 2 / e for o, e in zip(obs, exp))
        out.append(f'  注文の日ぶれ: 実際のばらつき ÷ 数の少なさだけのばらつき ＝ {math.sqrt(chi/(len(full)-1)):.2f}倍（1 なら全部が偶然の範囲）・1日の注文 {min(obs)}〜{max(obs)}件（見込み {min(exp):.1f}〜{max(exp):.1f}件）')
        # 前の日と次の日の続き方
        rr = [r[5] / r[1] for r in full]
        out.append(f'  粗利÷広告費 の前の日と次の日の相関 {corr(rr[:-1], rr[1:]):+.2f}（0 に近いほど、昨日の良し悪しは今日を教えない）')
    out.append('')
open('nano_cheap_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
