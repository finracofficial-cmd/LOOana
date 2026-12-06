# 12/06 15時台 ユーザー「ガラスクリーナーは本日時点で結構調子いい。追加する必要性あるのか疑う」: 伸縮ガラスクリーナーの日ごと（11/29〜12/06 15:09・12/06 は途中）
import json, os, collections, math
D = os.path.dirname(os.path.abspath(__file__)) + '/'; COST = 988
M = collections.defaultdict(lambda: [0, 0, 0]); AD = {}
for l in json.load(open(D + 'meta_glass_ad_1129_1206_1509_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]:
    d, s, a, c, i, k, p = [x.strip() for x in l.split(',')]; x = M[d]; x[0] += int(c); x[1] += int(i); x[2] += int(k or 0) if k != 'null' else 0
    AD[(d, s, a)] = (int(c), int(i), int(k) if k != 'null' else 0)
S = {r['day']: r for r in json.load(open(D + 'sales_glass_1129_1206_1509_raw.json', encoding='utf-8'))['data']['g']['tableData']['rows']}
def f(ds):
    c = sum(M[d][0] for d in ds); i = sum(M[d][1] for d in ds); k = sum(M[d][2] for d in ds); o = sum(int(S[d]['orders']) for d in ds)
    sal = sum(int(S[d]['gross_sales']) + int(S[d]['discounts']) for d in ds); q = sum(int(S[d]['net_items_sold']) for d in ds); gp = sal - q * COST
    return c, k, o, gp, f"広告費 {c:,}・押す人 {k/i*100:.2f}人・呼ぶ値段 {c/k:.0f}円・{o}注文・倍率 {gp/c:.2f}・利益 {(gp-c)/len(ds):+,.0f}/日・残る粗利 {gp/k:.0f}円"
out = []
for d in sorted(M): out.append(f"  {d[5:]}{'（15:09 まで・途中）' if d == '2026-12-06' else ''}: " + f([d])[4])
D7 = [d for d in sorted(M) if d < '2026-12-06']; c7, k7, o7, g7, t7 = f(D7); out.append('  7日 11/29〜12/05: ' + t7)
c6, k6, o6, g6, _ = f(['2026-12-06']); ex = o7 / c7 * c6; pge = sum(math.exp(-ex) * ex ** n / math.factorial(n) for n in range(o6, 60))
out.append(f"  12/06 途中: 7日の売れ方なら広告費 {c6:,} で {ex:.1f}注文 → 実際 {o6}注文（この数以上 {pge:.1%}・途中の数字）")
out.append('  12/06 広告ごと: ' + '・'.join(f"{s} の {a} {v[0]:,}円・{v[2]/v[1]*100:.2f}人・{v[0]/v[2]:.0f}円（{v[2]}クリック）" for (d, s, a), v in sorted(AD.items()) if d == '2026-12-06' and v[2]))
out.append(f"  再検討の線: 7日の残る粗利 {g7/k7:.0f}円 → 倍率 1.25 になる呼ぶ値段 {g7/k7/1.25:.0f}円")
open(D + 'glass_today_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
