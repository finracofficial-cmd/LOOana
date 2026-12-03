# -*- coding: utf-8 -*-
"""12/04 ユーザー「cpmとかクリック率とか記録遡れる限り遡って。その上でなんでクリック高いのか分析して」
アカウントの最初の日（2025-12-15）から 12/03 まで。クリック1回の値段 ＝ CPM ÷ クリック率 を、
 ① 月ごと・週ごと（アカウント全体）② 年代×性別 ③ 配置 ④ キャンペーンの「出してからの日数」⑤ 同じキャンペーンを週でつないだ指数 ⑥ 予算（広告費）を増やした日 に分ける。
入力（全部 Meta・data_query の結果そのまま）: acct_daily_20251215_1203_raw.json・camp_daily_20251215_0131_raw.json・ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json・
  o1202/meta_camp_1201_1202_raw.txt（12/01）・o1203/meta_camp_1202_1203_raw.txt（12/02 確定・12/03 暫定）・month_agegender_raw.json・month_placement_raw.json・week_agegender_0928_1203_raw.json・month_reach_raw.json"""
import json, re, collections, datetime as dt, statistics as st, math
R = '/home/user/LOOana/'; W = R + 'scripts/daily/ic1204/cpc/'
D = dt.date.fromisoformat; sh = lambda d, k: (D(d) + dt.timedelta(k)).isoformat()
z = lambda x: 0.0 if x in ('null', '') else float(x)
out = []
def P(x=''): print(x); out.append(x)
def table(f):
    s = json.load(open(f))['data']['data'].split('\n'); n0 = int(re.match(r'\[(\d+)\]', s[0]).group(1)); rows = [l.strip() for l in s[1:] if l.strip()]; assert len(rows) == n0, f; return rows
# ---------- アカウント日別 ----------
AC = {}
for l in table(W + 'acct_daily_20251215_1203_raw.json'):
    p = l.split(','); AC[p[0]] = [z(x) for x in p[1:]]   # cost, imp, reach, clicks, lpv, atc, pu, value
DAYS = sorted(d for d in AC if AC[d][0] > 0)
def acc(ds):
    v = [sum(AC[d][i] for d in ds if d in AC) for i in range(8)]; return v
def line(lab, ds):
    c, i, rc, cl, lpv, atc, pu, val = acc(ds); n = len([d for d in ds if d in AC and AC[d][0] > 0])
    return f"  {lab}: 広告費/日 {c/n:>8,.0f}・CPM {c/i*1000:>5,.0f}・クリック率 {cl/i:.2%}・クリック1回 {c/cl:>4.0f}円・Meta 購入÷クリック {pu/cl:.2%}・Meta 1購入の広告費 {c/pu if pu else 0:>6,.0f}・Meta 売上÷広告費 {val/c:.2f}"
P('■ ① アカウント全体（2025-12-15〜2026-12-03・Meta の数字。クリック＝リンクのクリック）')
months = sorted({d[:7] for d in DAYS})
for m in months: P(line(m, [d for d in DAYS if d[:7] == m]))
P('  週ごと（月〜日・9/28 から）:')
d0 = '2026-09-28'
while d0 <= '2026-12-03':
    ds = [sh(d0, i) for i in range(7) if sh(d0, i) <= '2026-12-03']; P(line(f"{d0[5:]}〜{ds[-1][5:]}", ds)); d0 = sh(d0, 7)
P('  日ごと（11/20〜）: ' + '・'.join(f"{d[5:]} CPM {AC[d][0]/AC[d][1]*1000:,.0f}｜{AC[d][3]/AC[d][1]:.2%}｜{AC[d][0]/AC[d][3]:.0f}円" for d in DAYS if d >= '2026-11-20'))
cp = sorted((AC[d][0] / AC[d][3], d) for d in DAYS if d >= '2026-04-01' and AC[d][3] > 300)
P(f"  4/1 以降の {len(cp)}日で、クリック1回が高かった日: " + '・'.join(f"{d[5:]} {v:.0f}円" for v, d in cp[::-1][:12]))
P(f"    いちばん安かった日: " + '・'.join(f"{d[5:]} {v:.0f}円" for v, d in cp[:5]))
# 分け方: クリック1回の比 ＝ CPM の比 ÷ クリック率の比
def cmp_(la, a, lb, b):
    A_, B_ = acc(a), acc(b); cpm = (B_[0] / B_[1]) / (A_[0] / A_[1]); ctr = (B_[3] / B_[1]) / (A_[3] / A_[1]); cpc = (B_[0] / B_[3]) / (A_[0] / A_[3])
    P(f"  {la} → {lb}: クリック1回 {A_[0]/A_[3]:.0f} → {B_[0]/B_[3]:.0f}円（×{cpc:.2f}）＝ CPM ×{cpm:.2f} ÷ クリック率 ×{ctr:.2f}")
P('  どちらで上がったか:')
rng = lambda a, b: [d for d in DAYS if a <= d <= b]
cmp_('5月', rng('2026-05-01', '2026-05-31'), '11/30〜12/03', rng('2026-11-30', '2026-12-03'))
cmp_('7月', rng('2026-07-01', '2026-07-31'), '11/30〜12/03', rng('2026-11-30', '2026-12-03'))
cmp_('9月', rng('2026-09-01', '2026-09-30'), '11/30〜12/03', rng('2026-11-30', '2026-12-03'))
cmp_('10月', rng('2026-10-01', '2026-10-31'), '11/30〜12/03', rng('2026-11-30', '2026-12-03'))
cmp_('11/1〜24', rng('2026-11-01', '2026-11-24'), '11/30〜12/03', rng('2026-11-30', '2026-12-03'))
cmp_('5月', rng('2026-05-01', '2026-05-31'), '11/1〜24', rng('2026-11-01', '2026-11-24'))
RM = {}
for l in table(W + 'month_reach_raw.json'):
    p = l.split(','); RM[p[0]] = [z(x) for x in p[1:]]
P('  月ごとの 届いた人数｜1人あたりの表示回数（その月の中）: ' + '・'.join(f"{k.replace('|','-')} {v[0]:,.0f}人｜{v[1]:.2f}回" for k, v in RM.items()))
# ---------- キャンペーン日別 ----------
C = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for f in (W + 'camp_daily_20251215_0131_raw.json', R + 'scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json'):
    for l in table(f):
        head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1); v = C[(camp, d)]; v[0] += z(c); v[1] += z(i); v[2] += z(k)
for f_, keep in (('scripts/daily/o1202/meta_camp_1201_1202_raw.txt', ('2026-12-01',)), ('scripts/daily/o1203/meta_camp_1202_1203_raw.txt', ('2026-12-02', '2026-12-03'))):
    for l in open(R + f_, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        head, c, i, k, lpv, atc, pu = l.strip().rsplit(',', 6); d, camp = head.split(',', 1)
        if d in keep: v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += float(k)
bad = [(d, round(sum(v[0] for (c, dd), v in C.items() if dd == d)), round(AC[d][0])) for d in DAYS if abs(sum(v[0] for (c, dd), v in C.items() if dd == d) - AC[d][0]) > max(300, AC[d][0] * 0.005)]
P(f"  （照合）キャンペーン別の広告費の合計とアカウントの広告費が 0.5% 以上ずれる日: {bad if bad else 'なし'}")
camps = sorted({c for c, _ in C})
FIRST = {}
for c in camps:
    ds = sorted(d for (cc, d), v in C.items() if cc == c and v[0] >= 1000)
    if ds: FIRST[c] = ds[0]
def cagg(keys):
    t = [0.0, 0.0, 0.0]
    for k in keys:
        v = C.get(k)
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
# ---------- ② 年代×性別 ----------
def grp(age, g):
    if g not in ('female', 'male') or age == 'Unknown': return None
    return ('女性' if g == 'female' else '男性') + ('18〜44' if age in ('18-24', '25-34', '35-44') else '45以上')
GM = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
for l in table(W + 'month_agegender_raw.json'):
    ym, age, g, c, i, k, pu = l.split(','); gg = grp(age, g)
    if gg:
        v = GM[ym.replace('|', '-')][gg]; v[0] += z(c); v[1] += z(i); v[2] += z(k); v[3] += z(pu)
GW = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
for l in table(W + 'week_agegender_0928_1203_raw.json'):
    yw, age, g, c, i, k, pu = l.split(','); gg = grp(age, g)
    if gg:
        v = GW[yw][gg]; v[0] += z(c); v[1] += z(i); v[2] += z(k); v[3] += z(pu)
GS = ('女性18〜44', '女性45以上', '男性18〜44', '男性45以上')
P()
P('■ ② 年代×性別（4つに分けた）: 表示の割合｜CPM｜クリック率｜クリック1回｜Meta 購入÷クリック')
def gl(lab, T):
    ti = sum(T[g][1] for g in GS); tc = sum(T[g][0] for g in GS); tk = sum(T[g][2] for g in GS)
    P(f"  {lab}（全体 CPM {tc/ti*1000:,.0f}・クリック1回 {tc/tk:.0f}円）: " + ' ／ '.join(f"{g} {T[g][1]/ti:.0%}｜{T[g][0]/T[g][1]*1000:,.0f}｜{T[g][2]/T[g][1]:.2%}｜{T[g][0]/T[g][2]:.0f}円｜{T[g][3]/T[g][2]:.2%}" for g in GS))
for ym in sorted(GM):
    if ym >= '2026-03': gl(ym, GM[ym])
WK = {'2026|40': '9/28〜', '2026|41': '10/5〜', '2026|42': '10/12〜', '2026|43': '10/19〜', '2026|44': '10/26〜', '2026|45': '11/2〜', '2026|46': '11/9〜', '2026|47': '11/16〜', '2026|48': '11/23〜', '2026|49': '11/30〜12/3'}
for yw in sorted(GW): gl('週 ' + WK[yw], GW[yw])
def decomp(la, A_, lb, B_, keys):
    ia = sum(A_[g][1] for g in keys); ib = sum(B_[g][1] for g in keys)
    cpm_a = sum(A_[g][0] for g in keys) / ia; cpm_b = sum(B_[g][0] for g in keys) / ib
    mix = sum((B_[g][1] / ib) * (A_[g][0] / A_[g][1]) for g in keys if A_[g][1] > 0) / cpm_a   # 顔ぶれ（割合）だけ後の時期にしたときの CPM の比
    ctr_a = sum(A_[g][2] for g in keys) / ia; ctr_b = sum(B_[g][2] for g in keys) / ib
    mixc = sum((B_[g][1] / ib) * (A_[g][2] / A_[g][1]) for g in keys if A_[g][1] > 0) / ctr_a
    P(f"  {la} → {lb}: CPM ×{cpm_b/cpm_a:.2f} ＝ 割合が変わった分 ×{mix:.2f} × 同じ区分の中 ×{cpm_b/cpm_a/mix:.2f}｜クリック率 ×{ctr_b/ctr_a:.2f} ＝ 割合の分 ×{mixc:.2f} × 同じ区分の中 ×{ctr_b/ctr_a/mixc:.2f}｜クリック1回 ×{(cpm_b/ctr_b)/(cpm_a/ctr_a):.2f} ＝ 割合の分 ×{mix/mixc:.2f} × 同じ区分の中 ×{(cpm_b/cpm_a/mix)/(ctr_b/ctr_a/mixc):.2f}")
P('  分け方（年代×性別 12区分で計算）:')
def cells(src, key):
    T = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for l in table(src):
        k0, age, g, c, i, k, pu = l.split(',')
        if k0.replace('|', '-') in key or k0 in key:
            if g in ('female', 'male') and age != 'Unknown': v = T[(age, g)]; v[0] += z(c); v[1] += z(i); v[2] += z(k)
    return T
ma = lambda *ms: cells(W + 'month_agegender_raw.json', set(ms)); wa = lambda *ws: cells(W + 'week_agegender_0928_1203_raw.json', set(ws))
K12 = [(a, g) for a in ('18-24', '25-34', '35-44', '45-54', '55-64', '65+') for g in ('female', 'male')]
decomp('5月', ma('2026-05'), '11月', ma('2026-11'), K12)
decomp('7月', ma('2026-07'), '11月', ma('2026-11'), K12)
decomp('9月', ma('2026-09'), '11月', ma('2026-11'), K12)
decomp('10月', ma('2026-10'), '11月', ma('2026-11'), K12)
decomp('9/28〜10/25 の4週', wa('2026|40', '2026|41', '2026|42', '2026|43'), '11/30〜12/3', wa('2026|49'), K12)
decomp('11/2〜22 の3週', wa('2026|45', '2026|46', '2026|47'), '11/30〜12/3', wa('2026|49'), K12)
decomp('11/23〜29', wa('2026|48'), '11/30〜12/3', wa('2026|49'), K12)
P('  同じ区分の CPM（週ごと・9/28〜 → 11/30〜12/3）:')
for a, g in (('55-64', 'male'), ('65+', 'male'), ('45-54', 'male'), ('45-54', 'female'), ('55-64', 'female'), ('25-34', 'female'), ('18-24', 'male')):
    v = [wa(w)[(a, g)] for w in sorted(WK)]
    P(f"    {'女性' if g=='female' else '男性'} {a}: CPM " + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in v) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.1%}" for x in v) + '｜クリック1回 ' + ' → '.join(f"{x[0]/x[2]:.0f}" for x in v))
# ---------- ③ 配置 ----------
PL = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
for l in table(W + 'month_placement_raw.json'):
    ym, pp, pos, c, i, k, pu = l.split(','); v = PL[ym.replace('|', '-')][(pp, pos)]; v[0] += z(c); v[1] += z(i); v[2] += z(k); v[3] += z(pu)
MAIN = (('instagram', 'feed'), ('instagram', 'instagram_reels'), ('instagram', 'instagram_stories'), ('facebook', 'feed'), ('facebook', 'facebook_reels'), ('threads', 'threads_feed'))
NMP = {('instagram', 'feed'): 'Instagram フィード', ('instagram', 'instagram_reels'): 'Instagram リール', ('instagram', 'instagram_stories'): 'Instagram ストーリーズ', ('facebook', 'feed'): 'Facebook フィード', ('facebook', 'facebook_reels'): 'Facebook リール', ('threads', 'threads_feed'): 'Threads'}
P()
P('■ ③ 配置（月ごと）: 表示の割合｜CPM｜クリック率｜クリック1回｜Meta 1購入の広告費')
for ym in sorted(PL):
    if ym < '2026-04': continue
    T = PL[ym]; ti = sum(v[1] for v in T.values())
    P(f"  {ym}: " + ' ／ '.join(f"{NMP[k]} {T[k][1]/ti:.0%}｜{T[k][0]/T[k][1]*1000:,.0f}｜{T[k][2]/T[k][1]:.2%}｜{T[k][0]/T[k][2]:.0f}円｜{T[k][0]/T[k][3] if T[k][3] else 0:,.0f}" for k in MAIN))
P('  分け方（主な6つの配置で計算）:')
decomp('5月', PL['2026-05'], '11月', PL['2026-11'], MAIN); decomp('9月', PL['2026-09'], '11月', PL['2026-11'], MAIN); decomp('10月', PL['2026-10'], '11月', PL['2026-11'], MAIN); decomp('11月', PL['2026-11'], '12/1〜3', PL['2026-12'], MAIN); decomp('10月', PL['2026-10'], '12/1〜3', PL['2026-12'], MAIN)
# ---------- ④ 出してからの日数 ----------
P()
P('■ ④ キャンペーンを「出してからの日数」で分ける（最初に 1,000円以上使った日を1日目）: 広告費の割合｜CPM｜クリック率｜クリック1回')
BK = (('1〜7日目', 1, 7), ('8〜14日目', 8, 14), ('15〜42日目', 15, 42), ('43日目〜', 43, 99999))
def age(c, d): return (D(d) - D(FIRST[c])).days + 1 if c in FIRST and d >= FIRST[c] else None
def bucket_tab(ds):
    T = {b[0]: [0.0, 0.0, 0.0] for b in BK}; T['カタログ'] = [0.0, 0.0, 0.0]
    for (c, d), v in C.items():
        if d not in ds or v[1] <= 0: continue
        if 'カタログ' in c: k = 'カタログ'
        else:
            a = age(c, d)
            if a is None: continue
            k = next(b[0] for b in BK if b[1] <= a <= b[2])
        for i in range(3): T[k][i] += v[i]
    return T
def bl(lab, ds):
    T = bucket_tab(set(ds)); tc = sum(v[0] for v in T.values())
    P(f"  {lab}: " + ' ／ '.join(f"{k} {v[0]/tc:.0%}｜{v[0]/v[1]*1000:,.0f}｜{v[2]/v[1]:.2%}｜{v[0]/v[2]:.0f}円" for k, v in T.items() if v[2] > 0))
for m in months:
    if m >= '2026-04': bl(m, [d for d in DAYS if d[:7] == m])
bl('11/1〜24', rng('2026-11-01', '2026-11-24')); bl('11/25〜12/03', rng('2026-11-25', '2026-12-03'))
# 出してからの週ごとの形（そのキャンペーンの最初の7日を1として）
P('  同じキャンペーンの中で、出してからの時期ごとの水準（最初の7日＝1・広告費 10万円以上で 28日以上出したキャンペーンの中央値）:')
rows = collections.defaultdict(list)
for c in camps:
    if c not in FIRST or 'カタログ' in c: continue
    ds = sorted(d for (cc, d), v in C.items() if cc == c and v[1] > 0)
    if sum(C[(c, d)][0] for d in ds) < 100000 or (D(ds[-1]) - D(FIRST[c])).days < 27: continue
    base = cagg([(c, d) for d in ds if age(c, d) and 1 <= age(c, d) <= 7])
    if base[2] < 50: continue
    for lab, lo, hi in (('8〜14日目', 8, 14), ('15〜28日目', 15, 28), ('29〜56日目', 29, 56), ('57日目〜', 57, 99999)):
        t = cagg([(c, d) for d in ds if age(c, d) and lo <= age(c, d) <= hi])
        if t[2] >= 50: rows[lab].append(((t[0] / t[1]) / (base[0] / base[1]), (t[2] / t[1]) / (base[2] / base[1]), (t[0] / t[2]) / (base[0] / base[2])))
for lab in ('8〜14日目', '15〜28日目', '29〜56日目', '57日目〜'):
    v = rows[lab]; P(f"    {lab}（{len(v)}本）: CPM ×{st.median(x[0] for x in v):.2f}・クリック率 ×{st.median(x[1] for x in v):.2f}・クリック1回 ×{st.median(x[2] for x in v):.2f}（クリック1回が最初の7日より高い {sum(1 for x in v if x[2] > 1)}本）")
# ---------- ⑤ 同じキャンペーンを週でつないだ指数 ----------
P()
P('■ ⑤ 同じキャンペーンどうしを週（月〜日）でつないだ指数（3/2 の週＝100。その週と前の週の両方に 3,000表示・30クリック以上あるキャンペーンだけ・その週の表示の割合でそろえる）')
P('   ＝商品の入れ替わりを除いた動き（相場の動き＋出し続けた広告の疲れ）。アカウントの数字との差が「入れ替わりの分」')
def wk(d0): return [sh(d0, i) for i in range(7)]
idx = {'cpm': 100.0, 'ctr': 100.0, 'cpc': 100.0}; d0 = '2026-03-09'; series = []
while d0 <= '2026-11-30':
    w1 = [d for d in wk(d0) if d <= '2026-12-03']; w0 = wk(sh(d0, -7))[:len(w1)]   # 最後の週（11/30〜12/3）は前の週の同じ曜日（月〜木）と比べる
    imp = cost = clk = pcost = pclk = 0.0; used = 0
    for c in camps:
        a = cagg([(c, d) for d in w1]); b = cagg([(c, d) for d in w0])
        if a[1] < 3000 or b[1] < 3000 or a[2] < 30 or b[2] < 30: continue
        used += 1; imp += a[1]; cost += a[0]; clk += a[2]; pcost += a[1] * b[0] / b[1]; pclk += a[1] * b[2] / b[1]
    if used >= 2:
        idx['cpm'] *= cost / pcost; idx['ctr'] *= clk / pclk; idx['cpc'] *= (cost / clk) / (pcost / pclk)
    A_ = acc(w1); series.append((d0, dict(idx), used, A_[0] / A_[1] * 1000, A_[3] / A_[1], A_[0] / A_[3]))
    d0 = sh(d0, 7)
base_acct = acc(wk('2026-03-02'))
for d0, ix, used, cpm, ctr, cpc in series:
    if D(d0).day <= 7 or d0 >= '2026-10-19':
        P(f"  {d0[5:]} の週: 指数 CPM {ix['cpm']:.0f}・クリック率 {ix['ctr']:.0f}・クリック1回 {ix['cpc']:.0f}（{used}本）｜アカウント CPM {cpm:,.0f}・クリック率 {ctr:.2%}・クリック1回 {cpc:.0f}円")
def ix_at(d): return next(x for x in series if x[0] == d)[1]
for la, a, lb, b in (('5/4 の週', '2026-05-04', '11/16 の週', '2026-11-16'), ('9/7 の週', '2026-09-07', '11/16 の週', '2026-11-16'), ('11/16 の週', '2026-11-16', '11/30 の週', '2026-11-30'), ('9/7 の週', '2026-09-07', '11/30 の週', '2026-11-30')):
    x, y = ix_at(a), ix_at(b); P(f"  {la} → {lb}: 同じキャンペーンどうしで CPM ×{y['cpm']/x['cpm']:.2f}・クリック率 ×{y['ctr']/x['ctr']:.2f}・クリック1回 ×{y['cpc']/x['cpc']:.2f}")
# ---------- ⑥ 広告費を増やした日 ----------
P()
P('■ ⑥ 1つのキャンペーンの広告費が前の3日の平均より増えた日・減った日に、CPM・クリック率・クリック1回がどう動いたか（4/1〜12/03・出して8日目以降・前の3日の平均が 5,000円/日以上・その日も前の3日も毎日配信）')
P('   その日 ÷ 前の3日の平均。同じ日の店全体の動き（ほかのキャンペーンの「その日 ÷ 前の3日」）で割ってある')
obs = []
for c in camps:
    if c not in FIRST or 'カタログ' in c: continue
    for (cc, d), v in C.items():
        if cc != c or d < '2026-04-01' or v[2] < 20: continue
        a = age(c, d)
        if a is None or a < 8: continue
        pv = [C.get((c, sh(d, -k))) for k in (1, 2, 3)]
        if any(x is None or x[2] < 10 for x in pv): continue
        b = [sum(x[i] for x in pv) / 3 for i in range(3)]
        if b[0] < 5000: continue
        # 店のほかのキャンペーン
        oth1 = cagg([(o, d) for o in camps if o != c]); oth0 = cagg([(o, sh(d, -k)) for o in camps if o != c for k in (1, 2, 3)])
        if oth1[2] < 100 or oth0[2] < 300: continue
        mcpm = (oth1[0] / oth1[1]) / (oth0[0] / oth0[1]); mctr = (oth1[2] / oth1[1]) / (oth0[2] / oth0[1])
        obs.append((v[0] / b[0], ((v[0] / v[1]) / (b[0] / b[1])) / mcpm, ((v[2] / v[1]) / (b[2] / b[1])) / mctr, d, c))
for lab, lo, hi in (('−30% より大きく減った', 0, 0.7), ('−30〜−10%', 0.7, 0.9), ('ほぼ同じ（±10%）', 0.9, 1.1), ('+10〜+30%', 1.1, 1.3), ('+30〜+60%', 1.3, 1.6), ('+60% より大きく増えた', 1.6, 99)):
    v = [o for o in obs if lo <= o[0] < hi]
    if len(v) < 5: continue
    P(f"  広告費 {lab}（{len(v)}日・広告費の中央値 ×{st.median(o[0] for o in v):.2f}）: CPM ×{st.median(o[1] for o in v):.2f}・クリック率 ×{st.median(o[2] for o in v):.2f}・クリック1回 ×{st.median(o[1]/o[2] for o in v):.2f}（クリック1回が上がった日 {sum(1 for o in v if o[1]/o[2] > 1)/len(v):.0%}）")
lx = [math.log(o[0]) for o in obs]; ly = [math.log(o[1] / o[2]) for o in obs]; mx, my = st.mean(lx), st.mean(ly)
beta = sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)
P(f"  全部の日（{len(obs)}日）でならすと: 広告費を 10% 増やすと クリック1回は {(1.1**beta-1):+.1%}・20% で {(1.2**beta-1):+.1%}・50% で {(1.5**beta-1):+.1%}（傾き {beta:.2f}。広告費が増えた日は Meta が「今日は安く取れる」と見た日も入るので、予算を上げた効き目そのものではない）")
open(W + 'cpc_history_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
