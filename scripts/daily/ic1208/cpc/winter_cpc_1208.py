# -*- coding: utf-8 -*-
"""冬にかけて「1人呼ぶ値段（クリック1回）」が上がっているか・どちらで上がったか（12/04 の cpc_history の続き・12/07 まで）
入力は Meta の問い合わせ結果をそのまま保存したもの（手で写した数字は無い）"""
import json, datetime as dt
B = '/home/user/LOOana/scripts/daily/'
def rows(path):
    d = json.load(open(path))['data']['data']
    head, *body = d.split('\n')
    cols = head[head.index('{')+1:head.index('}')].split(',')
    out = []
    for ln in body:
        ln = ln.strip()
        if not ln: continue
        # 名前にカンマは無い前提（確かめる）
        parts = ln.split(',')
        assert len(parts) == len(cols), ln
        r = dict(zip(cols, parts))
        for k in cols:
            if k not in ('date', 'adcampaign_name'):
                r[k] = 0.0 if r[k] in ('null', '') else float(r[k])
        out.append(r)
    return out
old = rows(B + 'ic1204/cpc/acct_daily_20251215_1203_raw.json')
new = rows(B + 'ic1208/cpc/meta_acct_daily_1130_1207_raw.json')
A = {r['date']: r for r in old}
for r in new: A[r['date']] = r          # 11/30〜12/03 は取り直した値で上書き（確定に近い）
# 照合: 取り直した 11/30〜12/03 と前の値の差
for r in new:
    o = {x['date']: x for x in old}.get(r['date'])
    if o: print(f"  照合 {r['date']}: 広告費 前 {o['cost']:,.0f} → 今 {r['cost']:,.0f}（{(r['cost']/o['cost']-1)*100:+.2f}%）・クリック {o['link_clicks']:.0f} → {r['link_clicks']:.0f}")
def agg(ds):
    c = sum(A[d]['cost'] for d in ds); i = sum(A[d]['impressions'] for d in ds); k = sum(A[d]['link_clicks'] for d in ds)
    return c, i, k
def line(lbl, ds):
    c, i, k = agg(ds)
    return f"  {lbl}: 広告費/日 {c/len(ds):>9,.0f}・1,000回見せる値段 {c/i*1000:>5,.0f}円・1,000回で押す人 {k/i*1000:>4.1f}人・1人呼ぶ値段 {c/k:>4.0f}円"
def drange(a, b):
    a = dt.date.fromisoformat(a); b = dt.date.fromisoformat(b)
    return [(a + dt.timedelta(n)).isoformat() for n in range((b - a).days + 1)]
print('■ ① アカウント全体（Meta・クリック＝リンクのクリック）')
for m in ['2026-04','2026-05','2026-06','2026-07','2026-08','2026-09','2026-10','2026-11']:
    ds = sorted(d for d in A if d.startswith(m))
    print(line(m, ds))
print(line('11/1〜24', drange('2026-11-01','2026-11-24')))
print(line('11/25〜29', drange('2026-11-25','2026-11-29')))
print(line('12/1〜7', drange('2026-12-01','2026-12-07')))
print('  週ごと（月〜日）:')
for a, b in [('2026-11-02','2026-11-08'),('2026-11-09','2026-11-15'),('2026-11-16','2026-11-22'),('2026-11-23','2026-11-29'),('2026-11-30','2026-12-06'),('2026-12-07','2026-12-07')]:
    print(line(f'{a[5:]}〜{b[5:]}', drange(a, b)))
print('  日ごと（11/30〜）: ' + '・'.join(f"{d[5:]} {A[d]['cost']/A[d]['impressions']*1000:,.0f}｜{A[d]['link_clicks']/A[d]['impressions']*1000:.1f}人｜{A[d]['cost']/A[d]['link_clicks']:.0f}円" for d in drange('2026-11-30','2026-12-07')))
def split(lbl, p, q):
    c1, i1, k1 = agg(p); c2, i2, k2 = agg(q)
    cpm = (c2/i2)/(c1/i1); ctr = (k2/i2)/(k1/i1); cpc = (c2/k2)/(c1/k1)
    print(f"  {lbl}: 1人呼ぶ値段 {c1/k1:.0f} → {c2/k2:.0f}円（×{cpc:.2f}）＝ 見せる値段 ×{cpm:.2f} ÷ 押す人 ×{ctr:.2f}")
print('  どちらで上がったか（アカウント）:')
may = sorted(d for d in A if d.startswith('2026-05')); jul = sorted(d for d in A if d.startswith('2026-07')); sep = sorted(d for d in A if d.startswith('2026-09')); octo = sorted(d for d in A if d.startswith('2026-10'))
n124 = drange('2026-11-01','2026-11-24'); d17 = drange('2026-12-01','2026-12-07')
split('5月 → 11/1〜24', may, n124)
split('11/1〜24 → 12/1〜7', n124, d17)
split('9月 → 12/1〜7', sep, d17)
split('10月 → 12/1〜7', octo, d17)
split('5月 → 12/1〜7', may, d17)

# ② 同じキャンペーンどうし（11/16〜12/07 のキャンペーン×日）
C = rows(B + 'ic1208/cpc/meta_camp_daily_1116_1207_raw.json')
# 照合: キャンペーンの合計とアカウント
for d in drange('2026-11-30','2026-12-07'):
    s = sum(r['cost'] for r in C if r['date'] == d)
    assert abs(s / A[d]['cost'] - 1) < 0.005, (d, s, A[d]['cost'])
print('  （照合）11/30〜12/07 のキャンペーン別の広告費の合計とアカウントの差は全日 0.5% 未満')
def camp(ds):
    o = {}
    for r in C:
        if r['date'] in ds:
            x = o.setdefault(r['adcampaign_name'], [0, 0, 0]); x[0] += r['cost']; x[1] += r['impressions']; x[2] += r['link_clicks']
    return o
def same(lbl, p, q, mi=3000, mk=30):
    """12/04 の ⑤ と同じ式: 後の期間の表示で前の期間の CPM・クリック率をそろえる（Σ後の広告費 ÷ Σ(後の表示×前の CPM)）"""
    P, Q = camp(p), camp(q)
    names = [n for n in Q if n in P and P[n][1] >= mi and P[n][2] >= mk and Q[n][1] >= mi * len(q) / len(p) and Q[n][2] >= mk * len(q) / len(p)]
    cost = sum(Q[n][0] for n in names); clk = sum(Q[n][2] for n in names)
    pcost = sum(Q[n][1] * P[n][0] / P[n][1] for n in names); pclk = sum(Q[n][1] * P[n][2] / P[n][1] for n in names)
    cpm, ctr = cost / pcost, clk / pclk
    print(f"  {lbl}（{len(names)}本・後の表示でそろえる）: 見せる値段 ×{cpm:.2f}・押す人 ×{ctr:.2f}・1人呼ぶ値段 ×{cpm/ctr:.2f}（{pcost/pclk:.0f} → {cost/clk:.0f}円）")
    return cpm, ctr
print('■ ② 同じキャンペーンどうし（商品の入れ替わりを除いた動き）')
w16 = drange('2026-11-16','2026-11-22'); w23 = drange('2026-11-23','2026-11-29'); w30 = drange('2026-11-30','2026-12-06'); d07 = ['2026-12-07']
n1824 = drange('2026-11-18','2026-11-24')
same('11/16の週 → 11/23の週', w16, w23)
same('11/23の週 → 11/30の週', w23, w30)
same('11/16の週 → 11/30の週', w16, w30)
same('11/18〜24 → 12/1〜7', n1824, d17)
same('11/18〜24 → 12/4〜7', n1824, drange('2026-12-04','2026-12-07'))
same('11/30の週 → 12/07（1日）', w30, d07)
# 3/2 の週＝100 の指数の続き（12/04 の ⑤: 11-23 の週 CPM 72・クリック率 35・クリック1回 207）
cpm, ctr = same('（指数用）11/23の週 → 11/30の週（全7日）', w23, w30)
print(f"  3/2 の週＝100 の指数（12/04 の ⑤ の 11-23 の週につなぐ）: 11-30 の週（7日）CPM {72*cpm:.0f}・クリック率 {35*ctr:.0f}・クリック1回 {207*cpm/ctr:.0f}")
print(f"  9/7 の週（CPM 76・クリック率 48・クリック1回 160）→ 11/30 の週: CPM ×{72*cpm/76:.2f}・クリック率 ×{35*ctr/48:.2f}・クリック1回 ×{207*cpm/ctr/160:.2f}")
print(f"  5/4 の週（CPM 59・クリック率 80・クリック1回 74）→ 11/30 の週: CPM ×{72*cpm/59:.2f}・クリック率 ×{35*ctr/80:.2f}・クリック1回 ×{207*cpm/ctr/74:.2f}")
print(f"  11/16 の週（CPM 67・クリック率 32・クリック1回 208）→ 11/30 の週: CPM ×{72*cpm/67:.2f}・クリック率 ×{35*ctr/32:.2f}・クリック1回 ×{207*cpm/ctr/208:.2f}")
print('  同じ曜日どうし（1週前）: ' )
for d in drange('2026-11-30','2026-12-07'):
    pd_ = (dt.date.fromisoformat(d) - dt.timedelta(7)).isoformat()
    same(f'    {pd_[5:]} → {d[5:]}', [pd_], [d], mi=500, mk=5)
