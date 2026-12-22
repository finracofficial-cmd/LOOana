# 12/22 11時台 ユーザー「昨日圧倒的に伸縮ガラスクリーナーが悪かった。昨日と今日とそれ以前で、なにをどうしたらいいか」
import json, re, csv, io, math, collections
F = lambda x: float(x) if x not in (None, '', 'null') else 0.0
S = json.load(open('shop_glass3_raw.json'))['data']; rows = lambda k: S[k]['tableData']['rows']
def meta(f):
    t = json.load(open(f))['data']['data']; h, *L = t.split('\n'); cols = re.search(r'\{(.*)\}', h).group(1).split(',')
    return [dict(zip(cols, next(csv.reader([l.strip()])))) for l in L if l.strip()]
H = meta('meta_glass_hourly_1208_1222_raw.json'); P = meta('meta_glass_place_1208_1222_raw.json')
COST = 988; out = []; w = out.append
def pois_le(k, m): return sum(math.exp(-m) * m**i / math.factorial(i) for i in range(int(k) + 1))
def bin_le(k, n, p): return sum(math.comb(int(n), i) * p**i * (1 - p)**(int(n) - i) for i in range(int(k) + 1))
D = [f'2026-12-{d:02d}' for d in range(8, 23)]
M = collections.defaultdict(lambda: collections.Counter()); MA = collections.defaultdict(collections.Counter); MH = collections.defaultdict(collections.Counter)
for r in H:
    h = int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2])
    for c in (M[r['date']], MA[(r['date'], r['adset_name'])], MH[(r['date'], h)]):
        c['cost'] += F(r['cost']); c['imp'] += F(r['impressions']); c['clk'] += F(r['link_clicks'])
V = collections.defaultdict(collections.Counter); VH = collections.defaultdict(collections.Counter)
for r in rows('hr'):
    for c in (V[r['day']], VH[(r['day'], int(r['hour_of_day']))]):
        c['s'] += F(r['sessions']); c['c'] += F(r['sessions_with_cart_additions']); c['k'] += F(r['sessions_that_reached_checkout']); c['o'] += F(r['sessions_that_completed_checkout']); c['t'] += F(r['average_session_duration']) * F(r['sessions'])
O = collections.defaultdict(collections.Counter); OA = collections.defaultdict(collections.Counter); OH = collections.defaultdict(collections.Counter)
AD = {'52565416390412': '伸縮ガラスクリーナー', '52590122221812': '伸縮ガラスクリーナー', '52574893796212': '伸縮ガラスクリーナー sabu', '52592442991012': '伸縮ガラスクリーナー sabu2', '52592441998612': '伸縮ガラスクリーナー sabu2', '52593676978812': '伸縮ガラスクリーナー sabu 3', '52593678404412': '伸縮ガラスクリーナー sabu 3'}
for r in rows('so'):
    if r['order_utm_content'] is None and False: pass
    a = AD.get(r['order_utm_content'] or '', 'ほか（印なし・別の広告）')
    for c in (O[r['day']], OA[(r['day'], a)], OH[(r['day'], int(r['hour_of_day']))]):
        c['o'] += F(r['orders']); c['u'] += F(r['net_items_sold']); c['g'] += F(r['gross_sales']) + F(r['discounts'])
def agg(days, hmax=None):
    z = collections.Counter()
    for d in days:
        if hmax is None: z.update(M[d]); z.update({'v_'+k: v for k, v in V[d].items()}); z.update({'o_'+k: v for k, v in O[d].items()})
        else:
            for h in range(hmax + 1):
                z.update(MH[(d, h)]); z.update({'v_'+k: v for k, v in VH[(d, h)].items()}); z.update({'o_'+k: v for k, v in OH[(d, h)].items()})
    return z
def line(n, z, k):
    gp = z['o_g'] - COST * z['o_u']; c = z['cost']
    return (f"  {n}: 広告費/日 {c/k:,.0f}｜1,000回 {c/z['imp']*1000:,.0f}円・押す {z['clk']/z['imp']:.2%}・1人 {c/z['clk']:.0f}円｜来訪/日 {z['v_s']/k:.0f}・カート {z['v_c']:.0f}（{z['v_c']/z['v_s']:.1%}）"
            f"・決済画面 {z['v_k']:.0f}→購入 {z['v_o']:.0f}（{z['v_o']/max(z['v_k'],1):.0%}）・来た100人 {z['v_o']/z['v_s']*100:.1f}件・滞在 {z['v_t']/z['v_s']:.0f}秒｜注文 {z['o_o']:.0f}・{z['o_u']:.0f}個・倍率 {gp/c:.2f}・利益/日 {(gp-c)/k:+,.0f}")
w('■ 終日どうし')
PER = [('12/08〜09（悪い2日）', D[0:2]), ('12/10〜16（良い7日）', D[2:9]), ('12/17〜18（悪い2日）', D[9:11]), ('12/19〜20（土日）', D[11:13]), ('12/21（昨日）', D[13:14])]
for n, ds in PER: w(line(n, agg(ds), len(ds)))
hmax = 10
w(f'■ 0〜{hmax}時台どうし（今日は途中）')
for n, ds in PER + [('12/22（今日）', D[14:15])]: w(line(n, agg(ds, hmax), len(ds)))
w('   日ごと（0〜10時台の 来訪・カート・購入 → 終日の倍率）')
for d in D:
    a = agg([d], hmax); z = agg([d]); gp = z['o_g'] - COST*z['o_u']
    w(f"    {d[5:]} {a['v_s']:.0f}・{a['v_c']:.0f}・{a['v_o']:.0f}｜滞在 {a['v_t']/a['v_s']:.0f}秒 → {gp/z['cost']:.2f}")
# 昨日の足りない分を段ごとに
base = agg(D[2:9] + D[11:13]); y = agg(['2026-12-21']); t = agg(['2026-12-22'])
bc, bk, bo = base['v_c']/base['v_s'], base['v_k']/base['v_c'], base['v_o']/base['v_k']
w('■ 昨日の足りない注文の中身（比べる元 = 良かった9日 12/10〜16・12/19〜20）')
w(f"  元: カート {bc:.1%}・カート→決済画面 {bk:.0%}・決済画面→購入 {bo:.0%}・来た100人 {base['v_o']/base['v_s']*100:.1f}件・1人 {base['cost']/base['clk']:.0f}円")
e = y['v_s'] * base['v_o']/base['v_s']
w(f"  12/21: 来訪 {y['v_s']:.0f} → 見込み購入 {e:.1f} → 実際 {y['v_o']:.0f}（この数以下 {pois_le(y['v_o'], e):.1%}）｜カート 見込み {y['v_s']*bc:.1f} → {y['v_c']:.0f}（{bin_le(y['v_c'], y['v_s'], bc):.0%}）｜決済画面 {y['v_k']:.0f}人の購入 見込み {y['v_k']*bo:.1f} → {y['v_o']:.0f}（{bin_le(y['v_o'], y['v_k'], bo):.1%}）")
w(f"  足りない {e-y['v_o']:.1f}件 = カートの手前 {(y['v_s']*bc - y['v_k']/bk)*bk*bo:.1f} + 決済画面で {y['v_k']*bo - y['v_o']:.1f}")
w(f"  12/22 途中: 来訪 {t['v_s']:.0f}・カート {t['v_c']:.0f}（見込み {t['v_s']*bc:.1f}・この数以下 {bin_le(t['v_c'], t['v_s'], bc):.0%}）・購入 {t['v_o']:.0f}（見込み {t['v_s']*base['v_o']/base['v_s']:.1f}）")
w('■ 広告セットごと（印つきの注文だけ・ほかの商品を買った分は入らない）')
for n, ds in PER[1:] + [('12/22（途中）', D[14:15])]:
    for a in ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu', '伸縮ガラスクリーナー sabu 3', 'ほか（印なし・別の広告）'):
        m, o = collections.Counter(), collections.Counter()
        for d in ds: m.update(MA[(d, a)]); o.update(OA[(d, a)])
        gp = o['g'] - COST*o['u']
        if m['clk']: w(f"  {n}｜{a}: 広告費 {m['cost']:,.0f}・1,000回 {m['cost']/m['imp']*1000:,.0f}円・押す {m['clk']/m['imp']:.2%}・1人 {m['cost']/m['clk']:.0f}円｜{o['o']:.0f}注文{o['u']:.0f}個・倍率 {gp/m['cost']:.2f}・{gp-m['cost']:+,.0f}")
        elif o['o']: w(f"  {n}｜{a}: {o['o']:.0f}注文{o['u']:.0f}個・粗利 {gp:,.0f}")
open('glass3_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# --- 追記: 良い日だけでなく、ふだん全部（12/08〜20）を元にした場合・昨日の時間帯・これからの線
z = agg(D[0:13]); w('■ ふだん全部（12/08〜20 の13日）を元にすると')
r = z['v_o']/z['v_s']; w(f"  来た100人 {r*100:.1f}件 → 12/21 の見込み {174*r:.1f}件 → 2件以下 {pois_le(2, 174*r):.0%}｜決済画面→購入 {z['v_o']/z['v_k']:.0%} → 8人中2人以下 {bin_le(2, 8, z['v_o']/z['v_k']):.1%}")
w('■ 12/21 の時間帯（来訪・カート・決済画面・購入）')
for a, b in ((0,8),(9,17),(18,23)):
    c = collections.Counter()
    for h in range(a, b+1): c.update(VH[('2026-12-21', h)])
    w(f"  {a}〜{b}時台: {c['s']:.0f}・{c['c']:.0f}・{c['k']:.0f}・{c['o']:.0f}")
w('■ 広告セットごとの合計（印つきの注文だけ）')
for n, ds in (('12/10〜16', D[2:9]), ('12/17〜21', D[9:14]), ('12/15〜21（7日）', D[7:14])):
    for a in ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'):
        m, o = collections.Counter(), collections.Counter()
        for d in ds: m.update(MA[(d, a)]); o.update(OA[(d, a)])
        gp = o['g'] - COST*o['u']
        w(f"  {n}｜{a}: 広告費 {m['cost']:,.0f}・押す {m['clk']/m['imp']:.2%}・1,000回 {m['cost']/m['imp']*1000:,.0f}円・1人 {m['cost']/m['clk']:.0f}円・クリック {m['clk']:.0f}｜{o['o']:.0f}注文（来た100クリック {o['o']/m['clk']*100:.1f}件）・来た1人から残る粗利 {gp/m['clk']:.0f}円・倍率 {gp/m['cost']:.2f}・{gp-m['cost']:+,.0f}")
def pr(ds):
    z = agg(ds); gp = z['o_g'] - COST*z['o_u']; return gp - z['cost'], z['cost']
p, c = pr(D[8:14]); w(f"■ 7日の倍率の先: 12/16〜21 の6日 利益 {p:+,.0f}・広告費 {c:,.0f}")
for n in (0, 2, 4, 5, 6): w(f"  今日 {n}個・広告費 11,000 なら 今日の倍率 {n*2992/11000:.2f}・7日 {(p + n*2992 - 11000)/(c + 11000) + 1:.2f}")
p, c = pr(D[9:14]); w(f"  12/24 朝の7日（12/17〜23）: 今日・明日とも 0個なら {(p-22000)/(c+22000)+1:.2f}・2個ずつなら {(p+4*2992-22000)/(c+22000)+1:.2f}・4個ずつなら {(p+8*2992-22000)/(c+22000)+1:.2f}")
open('glass3_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out[-32:]))
