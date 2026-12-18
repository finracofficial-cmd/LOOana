# 12/18 21時台 ユーザー「snsとかでいまのecの状況とかひろってみて」
# X の運用者の投稿「12/14 の Meta の障害のあと、使えなかった分を取り返すため、CPM が安く在庫の大きい配置に配信を出す」
# が LOOTY でも起きたかを、配置ごとの広告費の割合・1人呼ぶ値段・Meta が数えたカート÷クリックで確かめる。
import json, collections
t = json.load(open('meta_placement_1201_1218_raw.json'))['data']['data']
rows = [l.strip().split(',') for l in t.split('\n')[1:] if l.strip()]
G = {'instagram/instagram_reels': 'Instagram リール', 'instagram/feed': 'Instagram フィード', 'instagram/instagram_stories': 'Instagram ストーリーズ',
     'facebook/feed': 'Facebook フィード', 'facebook/facebook_reels': 'Facebook リール', 'threads/threads_feed': 'Threads'}
D = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0, 0]))
def num(x): return 0 if x == 'null' else float(x)
for r in rows:
    d, pp, pos = r[0], r[1], r[2]
    g = G.get(f"{pp}/{pos}", 'そのほか')
    v = D[d][g]; v[0] += num(r[3]); v[1] += num(r[5]); v[2] += num(r[6]); v[3] += num(r[7])
out = ['■ 日ごと: 広告費の割合（リール IG｜フィード IG｜Threads）・アカウントの1人呼ぶ値段・Meta が数えたカート÷クリック・購入÷クリック']
for d in sorted(D):
    tot = [sum(v[i] for v in D[d].values()) for i in range(4)]
    sh = lambda g: D[d][g][0] / tot[0]
    out.append(f"{d[5:]} 広告費 {tot[0]:,.0f}｜リール {sh('Instagram リール'):.0%}・フィード {sh('Instagram フィード'):.0%}・Threads {sh('Threads'):.0%}"
               f"｜1人 {tot[0]/tot[1]:.0f}円｜カート÷クリック {tot[2]/tot[1]:.1%}・購入÷クリック {tot[3]/tot[1]:.2%}")
def win(lo, hi):
    W = collections.defaultdict(lambda: [0.0, 0, 0, 0])
    for d in D:
        if lo <= d <= hi:
            for g, v in D[d].items():
                for i in range(4): W[g][i] += v[i]
    return W
A, B = win('2026-12-01', '2026-12-13'), win('2026-12-15', '2026-12-18')
ta = [sum(v[i] for v in A.values()) for i in range(4)]; tb = [sum(v[i] for v in B.values()) for i in range(4)]
out.append('\n■ 配置ごと（12/01〜12/13 → 12/15〜12/18）広告費の割合｜1人呼ぶ値段｜カート÷クリック')
for g in ['Instagram リール', 'Instagram フィード', 'Instagram ストーリーズ', 'Facebook フィード', 'Facebook リール', 'Threads', 'そのほか']:
    a, b = A[g], B[g]
    out.append(f"{g}: {a[0]/ta[0]:.0%} → {b[0]/tb[0]:.0%}｜{a[0]/a[1]:.0f} → {b[0]/b[1]:.0f}円｜{a[2]/a[1]:.1%} → {b[2]/b[1]:.1%}")
# 配置の割合が変わった分と、同じ配置の中の分
mix = sum((B[g][1]/tb[1] - A[g][1]/ta[1]) * (A[g][2]/A[g][1]) for g in A if A[g][1])
within = sum((B[g][1]/tb[1]) * (B[g][2]/B[g][1] - A[g][2]/A[g][1]) for g in A if A[g][1] and B[g][1])
out.append(f"カート÷クリック {ta[2]/ta[1]:.2%} → {tb[2]/tb[1]:.2%}（差 {tb[2]/tb[1]-ta[2]/ta[1]:+.2%}）＝ クリックの来た配置が変わった分 {mix:+.2%} ＋ 同じ配置の中で下がった分 {within:+.2%}")
open('placement_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
