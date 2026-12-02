# -*- coding: utf-8 -*-
"""12/02 15時台「何で今日パフォーマンス悪いんだ？？広告費すくないから？」
0〜14時台（〜14:59）で切り、11/11〜12/01 の同じ時刻（21日）と並べる。日中の数字なので予算の提案はしない。
入力（どれも結果をそのまま保存）:
  sales_h14_raw・sess_h14_raw・sess_source_h14_raw・prod_var_h14_raw（Shopify・hour_of_day <= 9）
  meta_hourly_1111_1202_raw（アカウント・日×時間）・meta_camp_hourly_1125_1202_raw（キャンペーン×日×時間・0〜14時台）
  meta_history_1201_1202utc_raw（変更履歴）・data/budget-snapshots.csv（日予算）
倍率＝（売上（値引後）−原価）÷広告費。原価は w1201.py の COST・VARC（販売数＝gross÷売価）。"""
import json, csv, io, re, math, collections, statistics as st, datetime, sys, os
sys.path.insert(0, '/home/user/LOOana/scripts/daily')
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'
src = open('/home/user/LOOana/scripts/daily/w1201.py', encoding='utf-8').read()
ns = {}
for k in ('COST', 'PRICE', 'MAP', 'VARC'):
    m = re.search(r'^' + k + r'=(\{.*?\})\s*(#.*)?$', src, re.M | re.S)
    ns[k] = eval(m.group(1))
COST, PRICE, VARC = ns['COST'], ns['PRICE'], ns['VARC']
T = "2026-12-02"; H = 14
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
for d, h, o, g, dis in json.load(open(D0 + 'sales_h14_raw.json'))['rows']:
    SO[d[:10]][0] += int(o); SO[d[:10]][1] += float(g) + float(dis)
SS = collections.defaultdict(lambda: [0, 0, 0, 0])
for d, h, s, c, ch, done in json.load(open(D0 + 'sess_h14_raw.json'))['rows']:
    a = SS[d[:10]]; a[0] += int(s); a[1] += int(c); a[2] += int(ch); a[3] += int(done)
SRC = collections.defaultdict(dict)
for d, srcn, s, done in json.load(open(D0 + 'sess_source_h14_raw.json'))['rows']: SRC[d[:10]][srcn] = (int(s), int(done))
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
for d, t, v, o, g, dis, nis in json.load(open(D0 + 'prod_var_h14_raw.json'))['rows']:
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
for r in table('meta_hourly_1111_1202_raw.json'): MH[r['date']][hr(r['hourly_stats_aggregated_by_advertiser_time_zone'])] = (z(r['cost']), z(r['impressions']), z(r['link_clicks']))
past = [d for d in sorted(SO) if d < T]; assert len(past) == 21 and past[0] == '2026-11-11', past
def ad(d, a=0, b=H): return sum(MH[d].get(h, (0, 0, 0))[0] for h in range(a, b + 1))
def imp(d, a=0, b=H): return sum(MH[d].get(h, (0, 0, 0))[1] for h in range(a, b + 1))
def clk(d, a=0, b=H): return sum(MH[d].get(h, (0, 0, 0))[2] for h in range(a, b + 1))
full = {d: sum(v[0] for v in MH[d].values()) for d in past}
# ---- 日予算（その日の朝の記録＋その日 07:59 までの変更）。変更は budget-snapshots の a/b…行（時刻は decisions.md に記録）。ここでは朝の記録の合計を使う ----
bud = collections.defaultdict(float)
for r in csv.DictReader(open('/home/user/LOOana/data/budget-snapshots.csv', encoding='utf-8')):
    if len(r['snapshot_date']) == 10: bud[r['snapshot_date']] += float(r['daily_budget'])
BT = 196500   # 12/02 07:57 以降（ic1202/moves/record_glass_1202.txt）。0時〜は 202,500 → 01:41 204,500 → 07:57 196,500
R = {}
for d in past + [T]:
    o, net = SO[d]; cg = sum(a[3] for a in PQ[d].values()); a_ = ad(d); s = SS[d]
    R[d] = dict(o=o, net=net, ad=a_, mer=net / a_, bai=(net - cg) / a_, prof=net - cg - a_, ses=s[0], cvr=s[3] / s[0], cart=s[1] / s[0], aov=net / o, cpm=a_ / imp(d) * 1000, ctr=clk(d) / imp(d) * 100 if clk(d) else None, cpc=a_ / clk(d) if clk(d) else None, spa=s[0] / a_ * 1000,
                soc=SRC[d].get('social', (0, 0))[0], dir=SRC[d].get('direct', (0, 0))[0], socc=SRC[d].get('social', (0, 1))[1] / max(1, SRC[d].get('social', (0, 1))[0]),
                bud=BT if d == T else bud[d], share=a_ / BT if d == T else a_ / bud[d], cpo=a_ / o)
P(f'■ ① 0〜14時台（〜14:59）: 今日（12/2 水） ↔ 11/11〜12/01 の同じ時刻（21日・11/23 祝日を含む）')
P(f'  Meta の取得 15:3x（fresh）・Shopify 15:3x。14時台までで切る（15時台は途中なので除く）')
rows = (('net', '売上（値引後）', '{:,.0f}'), ('o', '注文', '{:,.0f}'), ('ad', '広告費', '{:,.0f}'), ('share', '広告費÷その日の日予算の合計', '{:.1%}'), ('mer', '売上÷広告費', '{:.2f}'), ('bai', '倍率（(売上−原価)÷広告費）', '{:.2f}'), ('prof', '利益（売上−原価−広告費）', '{:,.0f}'),
        ('ses', '来訪', '{:,.0f}'), ('soc', '　うち social', '{:,.0f}'), ('dir', '　うち direct', '{:,.0f}'), ('spa', '広告費1,000円あたりの来訪', '{:.1f}'), ('cart', 'カート率', '{:.2%}'), ('cvr', '買う率', '{:.2%}'), ('socc', 'social の買う率', '{:.2%}'), ('aov', '1注文の売上', '{:,.0f}'),
        ('cpm', 'CPM', '{:,.0f}'), ('cpc', 'クリック1回の値段', '{:,.0f}'), ('cpo', '1注文あたりの広告費', '{:,.0f}'))
for k, lab, f in rows:
    v = [R[d][k] for d in past if R[d][k] is not None]; t = R[T][k]
    P(f'  {lab}: 今日 {f.format(t)}｜21日 {f.format(min(v))}〜{f.format(max(v))}（中央値 {f.format(st.median(v))}）｜今日より低い日 {sum(x < t for x in v)}/{len(v)}')
mons = [d for d in past if datetime.date.fromisoformat(d).weekday() == 2]
P('  水曜（' + '・'.join(d[5:] for d in mons) + '）: ' + '・'.join(f"{d[5:]} 広告費 {R[d]['ad']:,.0f}・注文 {R[d]['o']}・売上÷広告費 {R[d]['mer']:.2f}・倍率 {R[d]['bai']:.2f}" for d in mons))
rate = sum(R[d]['o'] for d in past) / sum(R[d]['ad'] for d in past); e = rate * R[T]['ad']; k = R[T]['o']
P(f"  注文の見込み（21日の 注文÷広告費 × 今日の広告費 {R[T]['ad']:,.0f}）{e:.1f}件 → 実際 {k}件・この数以下 {pl(e, k):.0%}・この数以上 {1 - pl(e, k - 1):.0%}")
rate2 = sum(R[d]['o'] for d in past) / sum(R[d]['ses'] for d in past); e2 = rate2 * R[T]['ses']
P(f"  注文の見込み（21日の 注文÷来訪 {rate2:.2%} × 今日の来訪 {R[T]['ses']:,}）{e2:.1f}件 → この数以下 {pl(e2, k):.0%}")
v = sorted(R[d]['bai'] for d in past)
P(f"  → 倍率 {R[T]['bai']:.2f} は 21日の範囲 {v[0]:.2f}〜{v[-1]:.2f} の{'中' if v[0] <= R[T]['bai'] <= v[-1] else '外'}・低いほうから {sum(x < R[T]['bai'] for x in v) + 1}番目")
P('  日ごと（0〜14時台の 広告費・倍率）: ' + '・'.join(f"{d[5:]} {R[d]['ad'] / 1000:.0f}千・{R[d]['bai']:.2f}" for d in past + [T]))
# ふだん 0〜14時台までに1日の何割を使うか → 今日のペースならどこまで使うか（目安・日中なので予算の判断には使わない）
sh = [ad(d) / full[d] for d in past]
P(f"  ふだん 0〜14時台までに、その日の広告費の {min(sh):.1%}〜{max(sh):.1%}（中央値 {st.median(sh):.1%}）を使う｜今日 {R[T]['ad']:,.0f} ÷ 中央値 ＝ {R[T]['ad'] / st.median(sh):,.0f}（日予算の合計 {BT:,} の {R[T]['ad'] / st.median(sh) / BT:.0%}）＝このまま進んだ場合の目安で、予測ではない")
fb = [full[d] / bud[d] for d in past]
P(f"  （参考）21日の 終日の広告費 ÷ その日の朝の日予算の合計: {min(fb):.0%}〜{max(fb):.0%}（中央値 {st.median(fb):.0%}）")
# ---- ② 時間ごと（今日 ↔ 11/25〜12/01 の同じ時間） ----
w7 = past[-7:]
P('■ ② 時間ごとの広告費・CPM: 今日 ↔ 11/25〜12/01 の同じ時間（最小〜最大）。★＝7日の最小より下・▲＝最大より上')
for h in range(0, H + 1):
    a7 = [MH[d].get(h, (0, 0, 0))[0] for d in w7]; c7 = [MH[d][h][0] / MH[d][h][1] * 1000 for d in w7 if MH[d].get(h, (0, 0))[1]]
    a, i_ = MH[T].get(h, (0, 0, 0))[0], MH[T].get(h, (0, 0, 0))[1]; cp = a / i_ * 1000 if i_ else 0
    fa = '★' if a < min(a7) else ('▲' if a > max(a7) else ''); fc = '★' if cp < min(c7) else ('▲' if cp > max(c7) else '')
    P(f"  {h:02d}時台: 広告費 {a:,.0f}{fa}（{min(a7):,.0f}〜{max(a7):,.0f}）｜表示 {i_:,.0f}（{min(MH[d].get(h, (0, 0))[1] for d in w7):,.0f}〜{max(MH[d].get(h, (0, 0))[1] for d in w7):,.0f}）｜CPM {cp:,.0f}{fc}（{min(c7):,.0f}〜{max(c7):,.0f}）")
# ---- ③ キャンペーン別（0〜14時台）: 今日 ↔ 11/25〜12/01 の同じ時刻 ----
camp = table('meta_camp_hourly_1125_1202_raw.json')
assert all(hr(r['hourly_stats_aggregated_by_advertiser_time_zone']) <= H for r in camp)
C = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
for r in camp:
    a = C[r['adcampaign_name']][r['date']]; a[0] += z(r['cost']); a[1] += z(r['impressions']); a[2] += z(r['link_clicks'])
s_camp = sum(C[c][T][0] for c in C); s_acc = ad(T)
P(f'■ ③ キャンペーン別（0〜14時台）: 今日 ↔ 11/25〜12/01 の同じ時刻（その時刻までに 500円以上使った日の平均）。キャンペーンの合計 {s_camp:,.0f}・アカウント {s_acc:,.0f}')
cn = lambda c: re.sub(r'\s*[vV]\d+$', '', c).strip()
lat = {}
for r in csv.DictReader(open('/home/user/LOOana/data/budget-snapshots.csv', encoding='utf-8')):
    if r['snapshot_date'] >= '2026-12-02': lat[(r['campaign'], r['adset'])] = float(r['daily_budget'])   # 11/30 の朝の記録 → 11/30a（04:32〜04:33 の変更）で上書き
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
    b = bnow[cn(c)]; assert b > 0, c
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
if oth: P('  広告を出していない商品の売上（0〜14時台）: ' + '・'.join(f"{p} {a[0]}注文{a[1]}個" for p, a in oth.items()))
# ---- ④ 変更履歴（日本時間 11/30 9時〜12/01 08時台） ----
hist = json.load(open(D0 + 'meta_history_1201_1202utc_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.fromisoformat(t.replace('+0000', '+00:00')) + datetime.timedelta(hours=9)).replace(tzinfo=None)
since = datetime.datetime(2026, 12, 2, 0, 0)
h30 = sorted((h for h in hist if jst(h['timestamp']) >= since), key=lambda h: h['timestamp'])
P(f"■ ④ Meta の変更履歴（12/2 0時〜・{len(h30)}件。いちばん新しい操作 {jst(max(h['timestamp'] for h in hist)).strftime('%m/%d %H:%M')}）")
for h in h30:
    cv = h['change_values']; nv = cv.get('new_value')
    if isinstance(nv, dict): nv = nv.get('new_value')
    ov = cv.get('old_value')
    if isinstance(ov, dict): ov = ov.get('old_value')
    P(f"  {jst(h['timestamp']).strftime('%H:%M')} {h['operation']}（{h['campaign_name']}）{ov if ov is not None else ''}→{nv if nv is not None else ''}")
open(D0 + 'today_h14.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ---- ⑤ 利益の差を「量」と「効率」に分ける（今日 ↔ 11/25〜12/01 の同じ時刻の平均） ----
w7a = sum(R[d]['ad'] for d in w7) / 7
w7g = sum(R[d]['net'] - sum(a[3] for a in PQ[d].values()) for d in w7) / 7
b7 = w7g / w7a; p7_ = w7g - w7a
vol = (b7 - 1) * (R[T]['ad'] - w7a); eff = (R[T]['bai'] - b7) * R[T]['ad']
P(f"■ ⑤ 利益の差の分け方（今日 ↔ 11/25〜12/01 の同じ時刻の平均）")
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
gl = [r for r in rows_ if r[1] == '伸縮ガラスクリーナー'][0]
bx = (R[T]['net'] - sum(a[3] for a in PQ[T].values()) - gl[0]) / R[T]['ad']
P(f"  ガラスクリーナーが7日の同じ時刻の倍率（{gl[2]:.2f}）だったら: 店の倍率 {R[T]['bai']:.2f} → {bx:.2f}・利益 {R[T]['prof']:,.0f} → {R[T]['prof'] - gl[0]:,.0f}")
# ガラスクリーナーのページ（0〜14時台）: 今日 ↔ 11/25〜12/01
LG = {r[0][:10]: list(map(int, r[2:])) for r in json.load(open(D0 + 'lp_glass_1118_1202_h14_raw.json'))['rows']}
s7 = [sum(LG[d][i] for d in w7) for i in range(4)]; tg = LG[T]
P(f"  ガラスクリーナーのページに着いた来訪（0〜14時台）: 今日 来訪 {tg[0]}・カート {tg[1]}（{tg[1] / tg[0]:.1%}）・決済画面 {tg[2]}・購入 {tg[3]}｜7日の合計 来訪 {s7[0]}・カート {s7[1]}（{s7[1] / s7[0]:.1%}）・決済画面 {s7[2]}・購入 {s7[3]}（決済画面からの完了 {s7[3] / s7[2]:.0%}）")
pc = s7[1] / s7[0]; ec = pc * tg[0]
P(f"    カート: 見込み {ec:.1f} → {tg[1]}・この数以下 {pl(ec, tg[1]):.0%}")
q = s7[3] / s7[2]; pb_ = sum(math.comb(tg[2], i) * q ** i * (1 - q) ** (tg[2] - i) for i in range(tg[3] + 1))
P(f"    決済画面 {tg[2]}人のうち購入 {tg[3]}（完了率 {q:.0%} なら {tg[3]}以下は {pb_:.1%}）")
eo = s7[3] / s7[0] * tg[0]
P(f"    来訪からの購入の見込み {eo:.1f} → {tg[3]}・この数以下 {pl(eo, tg[3]):.0%}")
P(f"    ガラスクリーナーのクリック（Meta）{C['伸縮ガラスクリーナー'][T][2]:.0f}・来訪÷クリック {tg[0] / C['伸縮ガラスクリーナー'][T][2]:.2f}（7日 {s7[0] / sum(C['伸縮ガラスクリーナー'][d][2] for d in w7):.2f}）")
# 量の分の内訳: ガラスクリーナーの予算の下げ ↔ ほかのキャンペーン
gA = C['伸縮ガラスクリーナー'][T][0]; g7a = sum(C['伸縮ガラスクリーナー'][d][0] for d in w7) / 7
P(f"  量の内訳（7日の実績があるキャンペーン {tot[0]:,.0f} ↔ {tot[1]:,.0f}・差 {tot[0] - tot[1]:+,.0f}）: ガラスクリーナー {gA - g7a:+,.0f}（日予算 37,000 → 29,000）・ほか {tot[0] - tot[1] - (gA - g7a):+,.0f}")
# 同じキャンペーンどうしのクリック率
ctr7 = cpm7 / 1000 / cpc7
P(f"  同じキャンペーンどうしのクリック率: 今日 {tk / ti:.2%} ↔ 7日（今日の広告費の割合でそろえた CPM÷クリック1回）{ctr7:.2%}（{tk / ti / ctr7 - 1:+.0%}）")
open(D0 + 'today_h14.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
