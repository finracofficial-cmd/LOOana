# -*- coding: utf-8 -*-
"""12/03 10時台「今時点のパフォーマンスで注文率、CVRかなり低いな。昨日までは高かったのに。なぜ？まだ偶然？」
0〜10時台（〜10:59）で切り、11/12〜12/02 の同じ時刻（21日）と並べる。日中の数字なので予算の提案はしない。
入力（どれも結果をそのまま保存）:
  sales_h10_raw・sess_h10_raw・sess_source_h10_raw・prod_var_h10_raw・lp_h10_raw・lp_daily_1126_1203_h10_raw（Shopify・hour_of_day <= 9・11:0x 取得）
  ../../ic1202/h14/meta_hourly_1111_1202_raw（アカウント・日×時間。12/02 は 0〜10時台まで）・../../ic1202/h14/meta_camp_hourly_1125_1202_raw（キャンペーン×日×時間・0〜10時台）
  meta_camp_hourly_1203_raw（今日・キャンペーン×時間・11:0x fresh）・meta_history_1203_1010_raw（変更履歴）・data/budget-snapshots.csv（日予算）・data/daily/daily_ad.csv（過去の終日の広告費）
倍率＝（売上（値引後）−原価）÷広告費。原価は w1202.py の COST・VARC（販売数＝gross÷売価）。"""
import json, csv, io, re, math, collections, statistics as st, datetime, sys, os
sys.path.insert(0, '/home/user/LOOana/scripts/daily')
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'
src = open('/home/user/LOOana/scripts/daily/w1202.py', encoding='utf-8').read()
ns = {}
for k in ('COST', 'PRICE', 'MAP', 'VARC'):
    m = re.search(r'^' + k + r'=(\{.*?\})\s*(#.*)?$', src, re.M | re.S)
    ns[k] = eval(m.group(1))
COST, PRICE, VARC = ns['COST'], ns['PRICE'], ns['VARC']
T = "2026-12-03"; H = 10
out = []
def P(s=''): print(s); out.append(s)
z = lambda x: 0.0 if x in ('null', '', None) else float(x)
def table(f):
    raw = json.load(open(D0 + f, encoding='utf-8'))['data']['data']; head, *lines = raw.split('\n'); cols = head[head.index('{') + 1:head.index('}')].split(',')
    return [dict(zip(cols, r)) for r in csv.reader(io.StringIO('\n'.join(l.strip() for l in lines))) if r]
hr = lambda s: int(s[:2])
pl = lambda e, k: sum(math.exp(-e + i * math.log(e) - math.lgamma(i + 1)) for i in range(k + 1)) if e > 0 else 1.0
# ---- Shopify: 日×時間 ----
SO = collections.defaultdict(lambda: [0, 0.0])   # 注文・売上（値引後）
for d, h, o, g, dis in json.load(open(D0 + 'sales_h10_raw.json'))['rows']:
    SO[d[:10]][0] += int(o); SO[d[:10]][1] += float(g) + float(dis)
SS = collections.defaultdict(lambda: [0, 0, 0, 0])
for d, h, s, c, ch, done in json.load(open(D0 + 'sess_h10_raw.json'))['rows']:
    a = SS[d[:10]]; a[0] += int(s); a[1] += int(c); a[2] += int(ch); a[3] += int(done)
SRC = collections.defaultdict(dict)
for d, srcn, s, done in json.load(open(D0 + 'sess_source_h10_raw.json'))['rows']: SRC[d[:10]][srcn] = (int(s), int(done))
# ---- 原価（商品×バリアント） ----
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
def vcost(n, v):
    if n == 'ナノガラス脱毛パッド': return VARC[n][0] if ('ホワイト' in v or 'グリーン' in v) else VARC[n][1]
    if n == '壁掛けディスペンサー': return VARC[n][0] if '3本' in v else VARC[n][1]
    if n == '高見えレザーヘッドレストフック': return VARC[n][0] if 'ブラック' in v else VARC[n][1]
    if n == 'クリア仕上げガラスクロス': return 836 if ('グレー' in v and '20' in v) else (717 if '20' in v else 757)
    if n == '防風あったか裏起毛パンツ': return {'S': 1140, 'M': 1148, 'L': 1219, 'XL': 1233, 'XXL': 1251}[v.split('/')[-1].strip()] if not ('グレー' in v and v.endswith('XL')) else 1338
    if n == 'すき間収納シートポケット': return 956 if 'レッド' in v else 760
    return COST[n]
PQ = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0.0, 0.0]))   # 日→商品→[注文, 個数, 売上(値引後), 原価]
nocost = set()
for d, t, v, o, g, dis, nis in json.load(open(D0 + 'prod_var_h10_raw.json'))['rows']:
    if not t: continue
    n = nm(t)
    if n.startswith('VIP特典'): continue
    g = float(g); dis = float(dis)
    if n == '優先配送':
        a = PQ[d[:10]][n]; a[2] += g + dis; continue
    if n not in PRICE: nocost.add(n); continue
    q = g / PRICE[n]
    if abs(q - round(q)) > 1e-6: q = int(nis)   # 窓の中で売価が違う場合は net_items_sold で代用（下で件数を出す）
    q = round(q); a = PQ[d[:10]][n]; a[0] += int(o); a[1] += q; a[2] += g + dis; a[3] += q * vcost(n, v)
assert not nocost, ('原価表にない商品', nocost)
# 売上の照合: 商品の合計（VIP 0円・優先配送を含む）＝ 店の売上
for d in SO:
    s = sum(a[2] for a in PQ[d].values())
    assert abs(s - SO[d][1]) < 1, (d, s, SO[d][1])
# ---- Meta: アカウント 日×時間 ----
MH = collections.defaultdict(dict)
OLD = D0 + '../../ic1202/h14/'
def table2(path):
    raw = json.load(open(path, encoding='utf-8'))['data']['data']; head, *lines = raw.split('\n'); cols = head[head.index('{') + 1:head.index('}')].split(',')
    return [dict(zip(cols, r)) for r in csv.reader(io.StringIO('\n'.join(l.strip() for l in lines))) if r]
for r in table2(OLD + 'meta_hourly_1111_1202_raw.json'): MH[r['date']][hr(r['hourly_stats_aggregated_by_advertiser_time_zone'])] = (z(r['cost']), z(r['impressions']), z(r['link_clicks']))
TODAY = table('meta_camp_hourly_1203_raw.json'); assert all(r['date'] == T for r in TODAY)
_t = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for r in TODAY:
    a = _t[hr(r['hourly_stats_aggregated_by_advertiser_time_zone'])]; a[0] += z(r['cost']); a[1] += z(r['impressions']); a[2] += z(r['link_clicks'])
assert max(_t) == H, sorted(_t)   # 取得は 11:0x。10時台まで入っている
MH[T] = {h: tuple(v) for h, v in _t.items()}
past = [d for d in sorted(SO) if d < T]; assert len(past) == 21 and past[0] == '2026-11-12', past
assert all(max(MH[d]) >= H for d in past)
def ad(d, a=0, b=H): return sum(MH[d].get(h, (0, 0, 0))[0] for h in range(a, b + 1))
def imp(d, a=0, b=H): return sum(MH[d].get(h, (0, 0, 0))[1] for h in range(a, b + 1))
def clk(d, a=0, b=H): return sum(MH[d].get(h, (0, 0, 0))[2] for h in range(a, b + 1))
full = collections.defaultdict(float)   # 終日の広告費は確定した記録（data/daily/daily_ad.csv。12/02 は 12/03 00時台の暫定）
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad.csv', encoding='utf-8')):
    if r['date'] in past: full[r['date']] += float(r['cost'])
assert all(full[d] > 0 for d in past)
# ---- 日予算（その日の朝の記録＋その日 07:59 までの変更）。変更は budget-snapshots の a/b…行（時刻は decisions.md に記録）。ここでは朝の記録の合計を使う ----
bud = collections.defaultdict(float)
for r in csv.DictReader(open('/home/user/LOOana/data/budget-snapshots.csv', encoding='utf-8')):
    if len(r['snapshot_date']) == 10: bud[r['snapshot_date']] += float(r['daily_budget'])
BT = 207500   # 12/03 00:28 以降（ic1203/ctr/history_1203_0030_raw.json）。0時〜 204,500 → 00:18 耳かき v2 停止 196,500 → 00:26〜00:28 の増額4件で 207,500
R = {}
for d in past + [T]:
    o, net = SO[d]; cg = sum(a[3] for a in PQ[d].values()); a_ = ad(d); s = SS[d]
    R[d] = dict(o=o, net=net, ad=a_, mer=net / a_, bai=(net - cg) / a_, prof=net - cg - a_, ses=s[0], cvr=s[3] / s[0], cart=s[1] / s[0], aov=net / o, cpm=a_ / imp(d) * 1000, ctr=clk(d) / imp(d) * 100 if clk(d) else None, cpc=a_ / clk(d) if clk(d) else None, spa=s[0] / a_ * 1000,
                soc=SRC[d].get('social', (0, 0))[0], dir=SRC[d].get('direct', (0, 0))[0], socc=SRC[d].get('social', (0, 1))[1] / max(1, SRC[d].get('social', (0, 1))[0]),
                bud=BT if d == T else bud[d], share=a_ / BT if d == T else a_ / bud[d], cpo=a_ / o)
P(f'■ ① 0〜10時台（〜10:59）: 今日（12/3 木） ↔ 11/12〜12/02 の同じ時刻（21日・11/23 祝日を含む）')
P(f'  Meta の取得 11:0x（fresh）・Shopify 11:0x。10時台までで切る（10時台は取り込みが少し残っている可能性がある）')
rows = (('net', '売上（値引後）', '{:,.0f}'), ('o', '注文', '{:,.0f}'), ('ad', '広告費', '{:,.0f}'), ('share', '広告費÷その日の日予算の合計', '{:.1%}'), ('mer', '売上÷広告費', '{:.2f}'), ('bai', '倍率（(売上−原価)÷広告費）', '{:.2f}'), ('prof', '利益（売上−原価−広告費）', '{:,.0f}'),
        ('ses', '来訪', '{:,.0f}'), ('soc', '　うち social', '{:,.0f}'), ('dir', '　うち direct', '{:,.0f}'), ('spa', '広告費1,000円あたりの来訪', '{:.1f}'), ('cart', 'カート率', '{:.2%}'), ('cvr', '買う率', '{:.2%}'), ('socc', 'social の買う率', '{:.2%}'), ('aov', '1注文の売上', '{:,.0f}'),
        ('cpm', 'CPM', '{:,.0f}'), ('cpc', 'クリック1回の値段', '{:,.0f}'), ('cpo', '1注文あたりの広告費', '{:,.0f}'))
for k, lab, f in rows:
    v = [R[d][k] for d in past if R[d][k] is not None]; t = R[T][k]
    P(f'  {lab}: 今日 {f.format(t)}｜21日 {f.format(min(v))}〜{f.format(max(v))}（中央値 {f.format(st.median(v))}）｜今日より低い日 {sum(x < t for x in v)}/{len(v)}')
mons = [d for d in past if datetime.date.fromisoformat(d).weekday() == 3]
P('  木曜（' + '・'.join(d[5:] for d in mons) + '）: ' + '・'.join(f"{d[5:]} 広告費 {R[d]['ad']:,.0f}・注文 {R[d]['o']}・売上÷広告費 {R[d]['mer']:.2f}・倍率 {R[d]['bai']:.2f}" for d in mons))
rate = sum(R[d]['o'] for d in past) / sum(R[d]['ad'] for d in past); e = rate * R[T]['ad']; k = R[T]['o']
P(f"  注文の見込み（21日の 注文÷広告費 × 今日の広告費 {R[T]['ad']:,.0f}）{e:.1f}件 → 実際 {k}件・この数以下 {pl(e, k):.0%}・この数以上 {1 - pl(e, k - 1):.0%}")
rate2 = sum(R[d]['o'] for d in past) / sum(R[d]['ses'] for d in past); e2 = rate2 * R[T]['ses']
P(f"  注文の見込み（21日の 注文÷来訪 {rate2:.2%} × 今日の来訪 {R[T]['ses']:,}）{e2:.1f}件 → この数以下 {pl(e2, k):.0%}")
v = sorted(R[d]['bai'] for d in past)
P(f"  → 倍率 {R[T]['bai']:.2f} は 21日の範囲 {v[0]:.2f}〜{v[-1]:.2f} の{'中' if v[0] <= R[T]['bai'] <= v[-1] else '外'}・低いほうから {sum(x < R[T]['bai'] for x in v) + 1}番目")
P('  日ごと（0〜10時台の 広告費・倍率）: ' + '・'.join(f"{d[5:]} {R[d]['ad'] / 1000:.0f}千・{R[d]['bai']:.2f}" for d in past + [T]))
# ふだん 0〜10時台までに1日の何割を使うか → 今日のペースならどこまで使うか（目安・日中なので予算の判断には使わない）
sh = [ad(d) / full[d] for d in past]
P(f"  ふだん 0〜10時台までに、その日の広告費の {min(sh):.1%}〜{max(sh):.1%}（中央値 {st.median(sh):.1%}）を使う｜今日 {R[T]['ad']:,.0f} ÷ 中央値 ＝ {R[T]['ad'] / st.median(sh):,.0f}（日予算の合計 {BT:,} の {R[T]['ad'] / st.median(sh) / BT:.0%}）＝このまま進んだ場合の目安で、予測ではない")
fb = [full[d] / bud[d] for d in past]
P(f"  （参考）21日の 終日の広告費 ÷ その日の朝の日予算の合計: {min(fb):.0%}〜{max(fb):.0%}（中央値 {st.median(fb):.0%}）")
# ---- ② 時間ごと（今日 ↔ 11/26〜12/02 の同じ時間） ----
w7 = past[-7:]
P('■ ② 時間ごとの広告費・CPM: 今日 ↔ 11/26〜12/02 の同じ時間（最小〜最大）。★＝7日の最小より下・▲＝最大より上')
for h in range(0, H + 1):
    a7 = [MH[d].get(h, (0, 0, 0))[0] for d in w7]; c7 = [MH[d][h][0] / MH[d][h][1] * 1000 for d in w7 if MH[d].get(h, (0, 0))[1]]
    a, i_ = MH[T].get(h, (0, 0, 0))[0], MH[T].get(h, (0, 0, 0))[1]; cp = a / i_ * 1000 if i_ else 0
    fa = '★' if a < min(a7) else ('▲' if a > max(a7) else ''); fc = '★' if cp < min(c7) else ('▲' if cp > max(c7) else '')
    P(f"  {h:02d}時台: 広告費 {a:,.0f}{fa}（{min(a7):,.0f}〜{max(a7):,.0f}）｜表示 {i_:,.0f}（{min(MH[d].get(h, (0, 0))[1] for d in w7):,.0f}〜{max(MH[d].get(h, (0, 0))[1] for d in w7):,.0f}）｜CPM {cp:,.0f}{fc}（{min(c7):,.0f}〜{max(c7):,.0f}）")
# ---- ③ キャンペーン別（0〜10時台）: 今日 ↔ 11/26〜12/02 の同じ時刻 ----
camp = [r for r in table2(OLD + 'meta_camp_hourly_1125_1202_raw.json') if hr(r['hourly_stats_aggregated_by_advertiser_time_zone']) <= H and r['date'] in past[-7:]] + TODAY
assert {r['date'] for r in camp} == set(past[-7:]) | {T}
C = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
for r in camp:
    a = C[r['adcampaign_name']][r['date']]; a[0] += z(r['cost']); a[1] += z(r['impressions']); a[2] += z(r['link_clicks'])
s_camp = sum(C[c][T][0] for c in C); s_acc = ad(T)
P(f'■ ③ キャンペーン別（0〜10時台）: 今日 ↔ 11/26〜12/02 の同じ時刻（その時刻までに 500円以上使った日の平均）。キャンペーンの合計 {s_camp:,.0f}・アカウント {s_acc:,.0f}')
cn = lambda c: re.sub(r'\s*[vV]\d+$', '', c).strip()
lat = {}
for r in csv.DictReader(open('/home/user/LOOana/data/budget-snapshots.csv', encoding='utf-8')):
    if r['snapshot_date'] >= '2026-12-03': lat[(r['campaign'], r['adset'])] = float(r['daily_budget'])   # 12/03 の朝の記録 → 12/03a（耳かき v2 停止）・12/03b（増額4件）で上書き
bnow = collections.Counter()
for (c_, a_), b_ in lat.items(): bnow[cn(c_)] += b_   # 広告セットが2つあるキャンペーン（ガラスクリーナー・W固定）は合計
assert sum(bnow.values()) == BT, sum(bnow.values())
c2p = {v: k for k, v in ns['MAP'].items()}
def prod_of(c):
    b = cn(c)
    return c2p.get(c) or c2p.get(b) or b
tot = [0.0, 0.0]
for c in sorted(C, key=lambda c: -C[c][T][0]):
    t = C[c][T]
    if t[0] <= 0: continue
    ps = [C[c][d] for d in w7 if C[c][d][0] > 500]
    b = bnow[cn(c)]
    if b <= 0: P(f"  {c}: 広告費 {t[0]:,.0f}（00:18 に停止）"); continue
    p = prod_of(c); pq = PQ[T].get(p, [0, 0, 0.0, 0.0])
    pb = (pq[2] - pq[3]) / t[0]
    line = f"  {c}: 広告費 {t[0]:,.0f}（日予算 {b:,.0f} の {t[0] / b:.0%}）"
    if len(ps) >= 3:
        pa = sum(x[0] for x in ps) / len(ps); pi = sum(x[1] for x in ps); pk = sum(x[2] for x in ps); pc = sum(x[0] for x in ps)
        tot[0] += t[0]; tot[1] += pa
        line += f"｜7日の同じ時刻 平均 {pa:,.0f}（今日は {t[0] / pa:.0%}・{len(ps)}日）｜CPM {t[0] / t[1] * 1000:,.0f}（7日 {pc / pi * 1000:,.0f}）・クリック1回 {t[0] / t[2] if t[2] else 0:,.0f}円（7日 {pc / pk:,.0f}）"
    else:
        line += f"｜7日の実績が3日未満｜CPM {t[0] / t[1] * 1000:,.0f}・クリック1回 {t[0] / t[2] if t[2] else 0:,.0f}円"
    if not c.startswith('カタログ'):
        line += f"｜Shopify {pq[0]}注文{pq[1]}個・倍率 {pb:.2f}"
        if len(ps) >= 3:
            dd = [d for d in w7 if C[c][d][0] > 500]; o7 = sum(PQ[d].get(p, [0])[0] for d in dd); a7 = sum(C[c][d][0] for d in dd)
            e = o7 / a7 * t[0]; k_ = pq[0]
            line += f"｜見込み {e:.1f}注文（7日の同じ時刻 {o7}注文）→ {'この数以下 ' + format(pl(e, k_), '.0%') if k_ <= e else 'この数以上 ' + format(1 - pl(e, k_ - 1), '.0%')}"
    else:
        line += '｜（商品に分けられない）'
    P(line)
P(f"  7日の実績があるキャンペーンの合計: 今日 {tot[0]:,.0f} ↔ 7日の同じ時刻の平均 {tot[1]:,.0f}（{tot[0] / tot[1]:.0%}）")
# 同じキャンペーンどうしの CPM・クリック1回（7日の実績があるキャンペーンだけ・今日の顔ぶれで重みをそろえる＝今日の広告費の割合で7日の値を平均）
same = [c for c in C if C[c][T][0] > 0 and len([1 for d in w7 if C[c][d][0] > 500]) >= 3]
ti = sum(C[c][T][1] for c in same); ta = sum(C[c][T][0] for c in same); tk = sum(C[c][T][2] for c in same)
def p7(c, j):
    ps = [C[c][d] for d in w7 if C[c][d][0] > 500]; return sum(x[0] for x in ps) / sum(x[j] for x in ps)
w = {c: C[c][T][0] / ta for c in same}
cpm7 = 1 / sum(w[c] / (p7(c, 1) * 1000) for c in same); cpc7 = 1 / sum(w[c] / p7(c, 2) for c in same)
P(f"  同じキャンペーンどうし（{len(same)}本・今日の広告費の割合でそろえた7日の値）: CPM 今日 {ta / ti * 1000:,.0f} ↔ 7日 {cpm7:,.0f}（{ta / ti * 1000 / cpm7 - 1:+.0%}）｜クリック1回 今日 {ta / tk:,.0f}円 ↔ 7日 {cpc7:,.0f}円（{ta / tk / cpc7 - 1:+.0%}）｜クリック率 今日 {tk / ti:.2%}")
newc = [c for c in C if C[c][T][0] > 0 and c not in same]
P(f"  出して日が浅い {'・'.join(newc)}: 広告費 {sum(C[c][T][0] for c in newc):,.0f}（今日の {sum(C[c][T][0] for c in newc) / s_acc:.0%}）・CPM {sum(C[c][T][0] for c in newc) / sum(C[c][T][1] for c in newc) * 1000:,.0f}")
oth = {p: a for p, a in PQ[T].items() if a[2] > 0 and not any(prod_of(c) == p for c in C if C[c][T][0] > 0)}
if oth: P('  広告を出していない商品の売上（0〜10時台）: ' + '・'.join(f"{p} {a[0]}注文{a[1]}個" for p, a in oth.items()))
open(D0 + 'today_h10.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ---- ⑤ 利益の差を「量」と「効率」に分ける（今日 ↔ 11/26〜12/02 の同じ時刻の平均） ----
w7a = sum(R[d]['ad'] for d in w7) / 7
w7g = sum(R[d]['net'] - sum(a[3] for a in PQ[d].values()) for d in w7) / 7
b7 = w7g / w7a; p7_ = w7g - w7a
vol = (b7 - 1) * (R[T]['ad'] - w7a); eff = (R[T]['bai'] - b7) * R[T]['ad']
P(f"■ ⑤ 利益の差の分け方（今日 ↔ 11/26〜12/02 の同じ時刻の平均）")
P(f"  7日の平均: 広告費 {w7a:,.0f}・倍率 {b7:.2f}・利益 {p7_:,.0f}｜今日: 広告費 {R[T]['ad']:,.0f}（{R[T]['ad'] / w7a:.0%}）・倍率 {R[T]['bai']:.2f}・利益 {R[T]['prof']:,.0f}")
P(f"  差 {R[T]['prof'] - p7_:+,.0f} ＝ 量の分（広告費が少ない分・7日の倍率のまま）{vol:+,.0f} ＋ 効率の分（倍率が低い分・今日の広告費で）{eff:+,.0f}")
assert abs(vol + eff - (R[T]['prof'] - p7_)) < 1
# 効率の分を商品ごとに: 今日の利益 −（7日の同じ時刻の倍率 − 1）× 今日の広告費
P('  効率の分の内訳（7日の実績があるキャンペーン。今日の利益 −（7日の同じ時刻の倍率−1）× 今日の広告費）:')
gs = 0.0; rows_ = []
for c in same:
    if c.startswith('カタログ'): continue
    p = prod_of(c); dd = [d for d in w7 if C[c][d][0] > 500]
    g7 = sum(PQ[d].get(p, [0, 0, 0.0, 0.0])[2] - PQ[d].get(p, [0, 0, 0.0, 0.0])[3] for d in dd); a7 = sum(C[c][d][0] for d in dd)
    pq = PQ[T].get(p, [0, 0, 0.0, 0.0]); gt = pq[2] - pq[3]; at = C[c][T][0]
    gap = (gt - at) - (g7 / a7 - 1) * at; gs += gap; rows_.append((gap, c, g7 / a7, gt / at, pq[0]))
for gap, c, x7, xt, o in sorted(rows_):
    P(f"    {c}: {gap:+,.0f}（倍率 7日 {x7:.2f} → 今日 {xt:.2f}・{o}注文）")
P(f"    合計 {gs:+,.0f}｜残り（カタログ・出して日が浅い3本・広告のない商品の売上の差）{eff - gs:+,.0f}")
# ---- ⑥ 商品ページ別（着いたページ・0〜10時台）: 今日 ↔ 11/26〜12/02 の同じ時刻 ----
LPD = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
for d, p_, s_, c_, ch_, dn_ in json.load(open(D0 + 'lp_daily_1126_1203_h10_raw.json'))['rows']:
    a = LPD[p_][d[:10]]; a[0] += int(s_); a[1] += int(c_); a[2] += int(ch_); a[3] += int(dn_)
tt = [sum(LPD[p_][T][i] for p_ in LPD) for i in range(4)]; t7 = [sum(LPD[p_][d][i] for p_ in LPD for d in w7) for i in range(4)]
P(f"■ ⑥ 着いたページ別（0〜10時台）: 今日 ↔ 11/26〜12/02 の同じ時刻の合計。全ページ 今日 来訪 {tt[0]}・カート {tt[1]}（{tt[1]/tt[0]:.1%}）・決済画面 {tt[2]}・購入 {tt[3]}（{tt[3]/tt[0]:.2%}・決済画面からの完了 {tt[3]/tt[2]:.0%}）｜7日 来訪 {t7[0]}・カート {t7[1]/t7[0]:.1%}・購入 {t7[3]/t7[0]:.2%}・完了 {t7[3]/t7[2]:.0%}")
ec_ = t7[1] / t7[0] * tt[0]; ep_ = t7[3] / t7[0] * tt[0]; q_ = t7[3] / t7[2]
bn = lambda k_, n_, p_: sum(math.comb(n_, i) * p_ ** i * (1 - p_) ** (n_ - i) for i in range(k_ + 1))
P(f"  全ページ: カートの見込み {ec_:.1f} → {tt[1]}（この数以下 {pl(ec_, tt[1]):.0%}・以上 {1 - pl(ec_, tt[1] - 1):.0%}）｜購入の見込み {ep_:.1f} → {tt[3]}（この数以下 {pl(ep_, tt[3]):.0%}）｜決済画面 {tt[2]}人のうち購入 {tt[3]}（7日の完了率 {q_:.0%} なら {tt[3]}以下は {bn(tt[3], tt[2], q_):.1%}）")
for p_ in sorted(LPD, key=lambda p_: -LPD[p_][T][0]):
    t_ = LPD[p_][T]
    if t_[0] < 12: continue
    s7_ = [sum(LPD[p_][d][i] for d in w7) for i in range(4)]
    if s7_[0] < 30: P(f"  {p_[:46]}: 来訪 {t_[0]}・カート {t_[1]}・決済画面 {t_[2]}・購入 {t_[3]}｜7日の実績が少ない（来訪 {s7_[0]}）"); continue
    e1 = s7_[1] / s7_[0] * t_[0]; e3 = s7_[3] / s7_[0] * t_[0]
    P(f"  {p_[:46]}: 来訪 {t_[0]}（7日の平均 {s7_[0]/7:.0f}）・カート {t_[1]}（{t_[1]/t_[0]:.1%}｜7日 {s7_[1]/s7_[0]:.1%}・見込み {e1:.1f}）・決済画面 {t_[2]}・購入 {t_[3]}（{t_[3]/t_[0]:.1%}｜7日 {s7_[3]/s7_[0]:.1%}・見込み {e3:.1f} → {'この数以下 ' + format(pl(e3, t_[3]), '.0%') if t_[3] <= e3 else 'この数以上 ' + format(1 - pl(e3, t_[3] - 1), '.0%')}）")
# ---- ⑦ 昨日（12/02）との違い: 終日と 0〜10時台 ----
y = '2026-12-02'
P(f"■ ⑦ 昨日との違い（0〜10時台）: 12/02 来訪 {R[y]['ses']:,}・注文 {R[y]['o']}・買う率 {R[y]['cvr']:.2%}・social の買う率 {R[y]['socc']:.2%}・広告費 {R[y]['ad']:,.0f}・倍率 {R[y]['bai']:.2f} ↔ 今日 来訪 {R[T]['ses']:,}・注文 {R[T]['o']}・買う率 {R[T]['cvr']:.2%}・social の買う率 {R[T]['socc']:.2%}・広告費 {R[T]['ad']:,.0f}・倍率 {R[T]['bai']:.2f}")
P('  日ごとの 0〜10時台の 来訪・注文・買う率（決済の完了÷来訪）: ' + '・'.join(f"{d[5:]} {R[d]['ses']}/{R[d]['o']}/{R[d]['cvr']:.1%}" for d in past[-10:] + [T]))
P('  時間ごと（今日）: ' + '・'.join(f"{h:02d}時 来訪{sum(int(s) for d, hh, s, c, ch, dn in json.load(open(D0 + 'sess_h10_raw.json'))['rows'] if d[:10] == T and int(hh) == h)}/注文{sum(int(o) for d, hh, o, g, di in json.load(open(D0 + 'sales_h10_raw.json'))['rows'] if d[:10] == T and int(hh) == h)}" for h in range(0, H + 1)))
# 同じキャンペーンどうしのクリック率
ctr7 = cpm7 / 1000 / cpc7
P(f"  同じキャンペーンどうしのクリック率: 今日 {tk / ti:.2%} ↔ 7日（今日の広告費の割合でそろえた CPM÷クリック1回）{ctr7:.2%}（{tk / ti / ctr7 - 1:+.0%}）")
open(D0 + 'today_h10.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ---- ⑧ 12/03 00:26〜00:28 に予算を上げた4本 ↔ 上げていない商品（7日の実績があるキャンペーン・カタログを除く） ----
RAISED = ['ナノガラス脱毛パッド', '2WAY防眩サンバイザー', '4-in-1マルチクリーナー', '360°マルチクリップ車載スマホホルダー']
P('■ ⑧ 昨夜（12/03 00:26〜00:28）予算を上げた4本 ↔ 上げていない商品（0〜10時台・7日の同じ時刻と比べる）')
for lab, grp in (('上げた4本', [c for c in same if c in RAISED]), ('上げていない商品', [c for c in same if c not in RAISED and not c.startswith('カタログ')])):
    at = sum(C[c][T][0] for c in grp); a7_ = 0.0; e = 0.0; o = 0; it = sum(C[c][T][1] for c in grp); kt = sum(C[c][T][2] for c in grp); g = 0.0; i7 = k7 = c7_ = 0.0
    for c in grp:
        p = prod_of(c); dd = [d for d in w7 if C[c][d][0] > 500]
        a7c = sum(C[c][d][0] for d in dd); o7c = sum(PQ[d].get(p, [0])[0] for d in dd)
        a7_ += a7c / len(dd); e += o7c / a7c * C[c][T][0]; pq = PQ[T].get(p, [0, 0, 0.0, 0.0]); o += pq[0]; g += pq[2] - pq[3]
        i7 += sum(C[c][d][1] for d in dd) / len(dd); k7 += sum(C[c][d][2] for d in dd) / len(dd)
    P(f"  {lab}（{len(grp)}本）: 広告費 {at:,.0f}（7日の同じ時刻の平均 {a7_:,.0f} の {at / a7_:.0%}）・表示 {it:,.0f}（{it / i7:.0%}）・クリック {kt:,.0f}（{kt / k7:.0%}）・クリック1回 {at / kt:,.0f}円（7日 {a7_ / k7:,.0f}円）｜注文 {o}（見込み {e:.1f} → この数以下 {pl(e, o):.1%}）・倍率 {g / at:.2f}")
P('  ※ 見込みは「7日の同じ時刻の 注文÷広告費 × 今日の広告費」。上げる商品は直前の成績が良い商品なので、上げなくても平常に戻る分が混ざる。11時間・1日だけの数字で、上げたせいとは言えない（4-2 の判定は 12/04 朝・12/03 の終日）')
open(D0 + 'today_h10.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ---- ⑨ 10時台だけ（10:00〜10:59）: 今日 ↔ 11/12〜12/02 の同じ時間。原価は「0〜10時台」−「0〜9時台」（../h09/prod_var_h09_raw.json・10:0x 取得）
out = open(D0 + 'today_h10.txt', encoding='utf-8').read().rstrip('\n').split('\n')
PQ9 = collections.defaultdict(lambda: [0, 0.0, 0.0])   # 日 → 注文の行数（商品ごと）・売上・原価
for d, t, v, o, g, dis, nis in json.load(open(D0 + '../h09/prod_var_h09_raw.json'))['rows']:
    if not t: continue
    n = nm(t)
    if n.startswith('VIP特典'): continue
    g = float(g); dis = float(dis)
    if n == '優先配送': PQ9[d[:10]][1] += g + dis; continue
    q = g / PRICE[n]
    if abs(q - round(q)) > 1e-6: q = int(nis)
    q = round(q); a = PQ9[d[:10]]; a[1] += g + dis; a[2] += q * vcost(n, v)
H10 = {}
SH = {(d[:10], int(h)): (int(o), float(g) + float(dis)) for d, h, o, g, dis in json.load(open(D0 + 'sales_h10_raw.json'))['rows']}
SE = {(d[:10], int(h)): (int(s), int(c), int(ch), int(dn)) for d, h, s, c, ch, dn in json.load(open(D0 + 'sess_h10_raw.json'))['rows']}
for d in past + [T]:
    o, net = SH.get((d, 10), (0, 0.0)); c10 = sum(a[3] for a in PQ[d].values()) - PQ9[d][2]
    n9 = PQ9[d][1]; assert abs((SO[d][1] - n9) - net) < 1, (d, SO[d][1] - n9, net)     # 10時台の売上＝（0〜10）−（0〜9）
    a10 = MH[d][10][0]; s = SE.get((d, 10), (0, 0, 0, 0))
    H10[d] = dict(o=o, net=net, ad=a10, mer=net / a10, bai=(net - c10) / a10, prof=net - c10 - a10, ses=s[0], done=s[3], cpm=a10 / MH[d][10][1] * 1000, cpc=a10 / MH[d][10][2] if MH[d][10][2] else None)
P('■ ⑨ 10時台だけ（10:00〜10:59）: 今日 ↔ 11/12〜12/02 の同じ時間（21日）。10時台の広告費は取り込みが残っている可能性がある')
for k, lab, f in (('ad', '広告費', '{:,.0f}'), ('ses', '来訪', '{:,.0f}'), ('o', '注文', '{:,.0f}'), ('net', '売上（値引後）', '{:,.0f}'), ('mer', '売上÷広告費', '{:.2f}'), ('bai', '倍率', '{:.2f}'), ('prof', '利益', '{:,.0f}'), ('cpm', 'CPM', '{:,.0f}'), ('cpc', 'クリック1回の値段', '{:,.0f}')):
    v = [H10[d][k] for d in past if H10[d][k] is not None]; t = H10[T][k]
    P(f"  {lab}: 今日 {f.format(t)}｜21日 {f.format(min(v))}〜{f.format(max(v))}（中央値 {f.format(st.median(v))}）｜今日より低い日 {sum(x < t for x in v)}/{len(v)}")
r10 = sum(H10[d]['o'] for d in past) / sum(H10[d]['ad'] for d in past); e10 = r10 * H10[T]['ad']; k10 = H10[T]['o']
P(f"  注文の見込み（21日の10時台の 注文÷広告費 × 今日の10時台の広告費）{e10:.1f}件 → 実際 {k10}件・この数以上 {1 - pl(e10, k10 - 1):.0%}")
P('  日ごとの10時台（注文・売上÷広告費）: ' + '・'.join(f"{d[5:]} {H10[d]['o']}件・{H10[d]['mer']:.2f}" for d in past + [T]))
# 0〜9時台 → 0〜10時台（今日）。0〜9時台は 10:0x の取得（../h09/today_h09.txt の①）と、今回の取得で 9時台までを切り直した値
a9 = ad(T, 0, 9); n9 = PQ9[T][1]; c9 = PQ9[T][2]
P(f"  今日の 0〜9時台（今回の取得で切り直し）: 広告費 {a9:,.0f}（10:0x の取得では 75,176）・売上 {n9:,.0f}・倍率 {(n9 - c9) / a9:.2f}・利益 {n9 - c9 - a9:,.0f} → 0〜10時台: 広告費 {R[T]['ad']:,.0f}・売上 {R[T]['net']:,.0f}・倍率 {R[T]['bai']:.2f}・利益 {R[T]['prof']:,.0f}")
# 過去21日: 0〜9時台の倍率がその日の 0〜10時台でどれだけ動いたか
dv = []
for d in past:
    a9d = ad(d, 0, 9); b9 = (PQ9[d][1] - PQ9[d][2]) / a9d; dv.append(R[d]['bai'] - b9)
P(f"  過去21日で、1時間足して倍率が動いた幅（0〜10時台 − 0〜9時台）: {min(dv):+.2f}〜{max(dv):+.2f}（中央値 {st.median(dv):+.2f}）｜今日 {R[T]['bai'] - (n9 - c9) / a9:+.2f}")
# 10時台の商品（今日）
P('  今日の10時台に売れた商品（0〜10時台 − 0〜9時台）:')
P9 = collections.defaultdict(lambda: [0, 0])
for d, t, v, o, g, dis, nis in json.load(open(D0 + '../h09/prod_var_h09_raw.json'))['rows']:
    if d[:10] == T and t and not nm(t).startswith('VIP特典') and nm(t) != '優先配送':
        q_ = float(g) / PRICE[nm(t)]
        P9[nm(t)][0] += int(o); P9[nm(t)][1] += int(nis) if abs(q_ - round(q_)) > 1e-6 else round(q_)   # 売価が変わった商品は net_items_sold（上の原価の計算と同じ扱い）
for p, a in sorted(PQ[T].items(), key=lambda x: -(x[1][1] - P9[x[0]][1])):
    if p == '優先配送': continue
    do = a[0] - P9[p][0]; dq = a[1] - P9[p][1]
    if dq: P(f"    {p}: {do}注文・{dq}個")
open(D0 + 'today_h10.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
