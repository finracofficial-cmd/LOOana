# -*- coding: utf-8 -*-
"""楽天スーパーSALE の始まりの夜（D 20〜23時台）と終わりの夜（終了日前日 20〜23時台・終了日 0〜8時台）に、
来た人がカートに入れる割合が下がっていたか（同じ時間の、同じ14日の他の日の中央値との比）。
楽天スーパーSALE: 6/4 20:00〜6/11 01:59・9/4 20:00〜9/11 01:59・12/4 20:00〜12/11 01:59（楽天の公式の告知。summary_external_1212.txt）
入力: shop_hourly_rakuten_ss_jun_sep_raw.json・../h18/shop_hourly_1120_1212_h18_raw.json"""
import json, datetime, statistics as st, math
def load(rows):
    H = {}
    for r in rows:
        t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
        H[(t.date().isoformat(), t.hour)] = (int(r['sessions'] or 0), int(r['sessions_with_cart_additions'] or 0), int(r['sessions_that_completed_checkout'] or 0))
    return H
a = json.load(open('shop_hourly_rakuten_ss_jun_sep_raw.json'))['data']
b = json.load(open('../h18/shop_hourly_1120_1212_h18_raw.json'))['data']
H = {}
H.update(load(a['jun']['tableData']['rows'])); H.update(load(a['sep']['tableData']['rows'])); H.update(load(b['s']['tableData']['rows']))
def blk(d, a0, b0):
    s = c = p = 0
    for h in range(a0, b0 + 1):
        x = H.get((d, h));
        if x: s += x[0]; c += x[1]; p += x[2]
    return s, c, p
def comp(d, a0, b0, pool):
    s, c, p = blk(d, a0, b0)
    ref = [blk(x, a0, b0) for x in pool if x != d]
    ref = [r for r in ref if r[0] > 0]
    rc = st.median(r[1] / r[0] for r in ref); rp = st.median(r[2] / r[0] for r in ref)
    # 窓ごとのばらつき（他の日のカート率の対数の標準偏差）
    sd = st.pstdev([math.log(r[1] / r[0]) for r in ref if r[1] > 0])
    z = math.log((c / s) / rc) / sd if c > 0 else float('-inf')
    return s, c, c / s / rc, p / s / rp, z, len(ref)
out = []
for name, start, end, pool_a, pool_b in [
        ('6月', '2026-06-04', '2026-06-10', '2026-06-01', '2026-06-14'),
        ('9月', '2026-09-04', '2026-09-10', '2026-09-01', '2026-09-14'),
        ('12月', '2026-12-04', '2026-12-10', '2026-11-27', '2026-12-12')]:
    pool = sorted({k[0] for k in H if pool_a <= k[0] <= pool_b})
    nxt = (datetime.date.fromisoformat(end) + datetime.timedelta(days=1)).isoformat()
    out.append(f'■ 楽天スーパーSALE {name}（比べる日: {pool_a[5:]}〜{pool_b[5:]} の同じ時間の真ん中）')
    for lbl, d, a0, b0 in [('始まりの夜 20〜23時台', start, 20, 23), ('終わりの夜 20〜23時台', end, 20, 23), ('終わった朝 0〜8時台', nxt, 0, 8)]:
        s, c, rc, rp, z, n = comp(d, a0, b0, pool)
        out.append(f'  {lbl:<16} {d[5:]} 来訪 {s:>5}・カート {c:>4}（×{rc:.2f}・{z:+.1f}σ）・来訪あたり購入 ×{rp:.2f}')
open('rakuten_end_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
