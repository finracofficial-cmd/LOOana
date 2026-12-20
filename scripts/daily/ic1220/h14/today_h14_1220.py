# 12/20 15時 ユーザー「今時点のパフォーマンスで軌道修正したほうがよいものとかおしえてくれよ」
# 入力: shop_h14_1220_raw.json（店全体・今日の時間別と過去の 0〜14時台）・prod_lp_h14_1213_1220_raw.json（商品×日・着いたページ×日 0〜14時台）
#       meta_ads_today_1220_raw.json（今日の広告ごと・15時台の途中まで）・meta_hourly_1206_1220_raw.json（アカウントの時間別）
#       data/daily/daily_ad_video.csv・data/daily/daily_utm_content.csv（12/19 まで）・data/budget-snapshots.csv
import json, re, csv, math, collections, statistics as st
R = '/home/user/LOOana/'
out = []
def P(*a): out.append(' '.join(str(x) for x in a))
def pois_le(k, m): return sum(math.exp(-m) * m**i / math.factorial(i) for i in range(int(k) + 1))
def pois_ge(k, m): return 1 - pois_le(k - 1, m) if k > 0 else 1.0
def short(t):
    t = re.sub(r'【[^】]*】', '', t or ''); return t.replace('LOOTY', '').strip()
def meta(f):
    L = json.load(open(f))['data']['data'].splitlines()
    hdr = L[0][L[0].index('{') + 1:L[0].index('}')].split(',')
    return [dict(zip(hdr, next(csv.reader([l.strip()])))) for l in L[1:]]
def num(x):
    try: return float(x)
    except: return 0.0
TODAY = '2026-12-20'
# ---------- A. 店全体 0〜14時台 ----------
S = json.load(open('shop_h14_1220_raw.json'))['data']
hs = {r['day']: r for r in S['hist']['tableData']['rows']}
ho = {r['day']: r for r in S['histo']['tableData']['rows']}
def line(s, o):
    return (int(s['sessions']), int(s['sessions_with_cart_additions']), int(s['sessions_that_reached_checkout']),
            int(s['sessions_that_completed_checkout']), int(o['orders']), int(o['gross_sales']) + int(o['discounts']))
past = [d for d in sorted(hs) if d < TODAY and d != '2026-12-14'][-21:]
H = {d: line(hs[d], ho[d]) for d in past}
T = line(hs[TODAY], ho[TODAY])
def rank(v, arr): return sum(1 for a in arr if a < v)
P(f'■ A. 店全体 0〜14時台（今日 ↔ 過去21日の同じ時刻・{past[0]}〜{past[-1]}・12/14 は Meta の障害で除く）')
for i, n in enumerate(['来訪', 'カートに入れた', '決済画面', '購入', '注文', '実売']):
    arr = [H[d][i] for d in past]
    P(f'  {n}: 今日 {T[i]:,}｜{min(arr):,}〜{max(arr):,}・真ん中 {st.median(arr):,.0f}・今日より少ない日 {rank(T[i], arr)}/21')
cr = [H[d][1] / H[d][0] for d in past]; cv = [H[d][4] / H[d][0] for d in past]
P(f'  カートに入れる割合: 今日 {T[1]/T[0]:.2%}｜{min(cr):.2%}〜{max(cr):.2%}・真ん中 {st.median(cr):.2%}・低い日 {rank(T[1]/T[0], cr)}/21')
P(f'  来訪あたり注文: 今日 {T[4]/T[0]:.2%}｜{min(cv):.2%}〜{max(cv):.2%}・真ん中 {st.median(cv):.2%}・低い日 {rank(T[4]/T[0], cv)}/21')
pc = sum(H[d][4] for d in past) / sum(H[d][0] for d in past); m = T[0] * pc
P(f'  来訪×過去21日の割合 {pc:.2%} ＝ 見込み {m:.1f}件 → 実際 {T[4]}（この数以下 {pois_le(T[4], m):.0%}）・来訪×3% ＝ {T[0]*0.03:.1f}（幅 {T[0]*0.03-2*math.sqrt(T[0]*0.03):.0f}〜{T[0]*0.03+2*math.sqrt(T[0]*0.03):.0f}）')
oh = {int(r['hour_of_day']): int(r['orders']) for r in S['o']['tableData']['rows']}
sh = {int(r['hour_of_day']): r for r in S['s']['tableData']['rows']}
P('  時間別（来訪｜カート｜注文）: ' + '  '.join(f"{h}時 {sh[h]['sessions']}｜{sh[h]['sessions_with_cart_additions']}｜{oh.get(h,0)}" for h in range(15) if h in sh))
# ---------- B. 広告の側（アカウント・0〜14時台） ----------
MH = meta('meta_hourly_1206_1220_raw.json')
sp = collections.defaultdict(lambda: [0.0] * 24); im = collections.defaultdict(lambda: [0.0] * 24); cl = collections.defaultdict(lambda: [0.0] * 24)
for r in MH:
    h = int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2])
    sp[r['date']][h] += num(r['cost']); im[r['date']][h] += num(r['impressions']); cl[r['date']][h] += num(r['link_clicks'])
B = collections.OrderedDict(); state = {}
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    sd = r['snapshot_date']; base = sd[:10]
    if sd == base and base not in B: state = {}
    state[(r['campaign'], r['adset'])] = num(r['daily_budget'])
    B[base] = sum(state.values())
pd_ = [d for d in sorted(sp) if d != TODAY and d != '2026-12-14']
def agg(d, hrs=15): return sum(sp[d][:hrs]), sum(im[d][:hrs]), sum(cl[d][:hrs])
s, i, c = agg(TODAY)
shares = [agg(d)[0] / B[d] for d in pd_]; cpms = [agg(d)[0] / agg(d)[1] * 1000 for d in pd_]
ctrs = [agg(d)[2] / agg(d)[1] for d in pd_]; cpcs = [agg(d)[0] / agg(d)[2] for d in pd_]
P('')
P(f'■ B. 広告の側 0〜14時台（今日 ↔ {pd_[0]}〜{pd_[-1]}・12/14 を除く {len(pd_)}日）')
P(f'  広告費 {s:,.0f}円 ÷ 日予算 {B[TODAY]:,.0f} ＝ {s/B[TODAY]:.0%}（{min(shares):.0%}〜{max(shares):.0%}・真ん中 {st.median(shares):.0%}）')
P(f'  1,000回見せる値段 {s/i*1000:,.0f}円（{min(cpms):,.0f}〜{max(cpms):,.0f}・真ん中 {st.median(cpms):,.0f}・高い日 {sum(1 for x in cpms if x > s/i*1000)}/{len(pd_)}）')
P(f'  クリック率 {c/i:.2%}（{min(ctrs):.2%}〜{max(ctrs):.2%}・真ん中 {st.median(ctrs):.2%}）')
P(f'  1人呼ぶ値段 {s/c:.0f}円（{min(cpcs):.0f}〜{max(cpcs):.0f}・真ん中 {st.median(cpcs):.0f}・今日より安い日 {sum(1 for x in cpcs if x < s/c)}/{len(pd_)}）')
P(f'  14時台だけ: 広告費 {sp[TODAY][14]:,.0f}・クリック {cl[TODAY][14]:.0f}（同じ時間の真ん中 {st.median([sp[d][14] for d in pd_]):,.0f}・{st.median([cl[d][14] for d in pd_]):.0f}）')
# ---------- C. 広告セットごと（今日 ↔ 12/13〜12/19 の7日〔12/14 を除く〕・印つきの注文） ----------
AT = meta('meta_ads_today_1220_raw.json')
UT = json.load(open('shop_h14_1220_raw.json'))['data']['utm']['tableData']['rows']
ut_today = collections.Counter(); ut_today_s = collections.Counter()
for r in UT:
    ut_today[r['order_utm_content']] += int(r['orders']); ut_today_s[r['order_utm_content']] += int(r['gross_sales']) + int(r['discounts'])
ALIAS = {'52575817432012': '52550574687012', '52575817434812': '52550574687012', '52592442991012': '52592441998612'}
ad7 = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if '2026-12-13' <= r['date'] <= '2026-12-19' and r['date'] != '2026-12-14':
        k = (r['campaign'], r['adset']); ad7[k]['cost'] += num(r['cost']); ad7[k]['imp'] += num(r['imp']); ad7[k]['clk'] += num(r['link_clicks'])
        ad7[k]['ids'] += 0; ad7[k]['id:' + r['ad_id']] = 1
u7 = collections.Counter()
for r in csv.DictReader(open(R + 'data/daily/daily_utm_content.csv', encoding='utf-8')):
    if '2026-12-13' <= r['date'] <= '2026-12-19' and r['date'] != '2026-12-14':
        u7[ALIAS.get(r['utm_content'], r['utm_content'])] += int(r['orders'])
td = collections.defaultdict(lambda: collections.Counter())
for r in AT:
    k = (r['adcampaign_name'], r['adset_name']); td[k]['cost'] += num(r['cost']); td[k]['imp'] += num(r['impressions'])
    td[k]['clk'] += num(r['link_clicks']); td[k]['atc'] += num(r['offsite_conversions_fb_pixel_add_to_cart']); td[k]['pur'] += num(r['offsite_conversions_fb_pixel_purchase'])
    td[k]['ord'] += ut_today[ALIAS.get(r['ad_id'], r['ad_id'])] + sum(ut_today[a] for a, b in ALIAS.items() if b == r['ad_id'])
    td[k]['id:' + r['ad_id']] = 1
P('')
P('■ C. 広告セットごと 今日（15時台の途中まで）↔ 12/13〜12/19 の7日（12/14 を除く6日）')
P('  広告セット｜今日 広告費・クリック・1人呼ぶ値段（7日）｜クリック率（7日）｜印つきの注文 今日（7日のクリックあたりの割合での見込み・この数以下）｜Meta カート・購入')
for k in sorted(td, key=lambda k: -td[k]['cost']):
    t = td[k]; a = ad7.get(k)
    if t['cost'] <= 0: continue
    cpc = t['cost'] / t['clk'] if t['clk'] else float('nan'); ctr = t['clk'] / t['imp'] if t['imp'] else 0
    if a and a['clk']:
        ids = [x[3:] for x in a if x.startswith('id:')]
        o7 = sum(u7[x] for x in ids)
        rate = o7 / a['clk']; exp = rate * t['clk']
        base = f"{a['cost']/a['clk']:.0f}円"; bctr = f"{a['clk']/a['imp']:.2%}"
        oo = f"{t['ord']}（見込み {exp:.1f}・以下 {pois_le(t['ord'], exp):.0%}｜7日 {o7}件/{a['clk']:.0f}クリック）"
    else:
        base = '—'; bctr = '—'; oo = f"{t['ord']}（7日の数字なし）"
    P(f"  {k[1]}｜{t['cost']:,.0f}・{t['clk']:.0f}・{cpc:.0f}円（{base}）｜{ctr:.2%}（{bctr}）｜{oo}｜{t['atc']:.0f}・{t['pur']:.0f}")
# ---------- D. 商品ごと 0〜14時台（今日 ↔ 12/13〜12/19〔12/14 除く〕の同じ時刻） ----------
D = json.load(open('prod_lp_h14_1213_1220_raw.json'))['data']
po = collections.defaultdict(lambda: collections.Counter())
for r in D['pd']['tableData']['rows']:
    if not r['product_title'] or 'VIP' in r['product_title'] or r['product_title'] == '優先配送': continue
    n = short(r['product_title']); po[n][r['day'] + 'o'] += int(r['orders']); po[n][r['day'] + 'u'] += int(r['net_items_sold'])
BASE = ['2026-12-13', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18', '2026-12-19']
lp = collections.defaultdict(lambda: collections.Counter())
for r in D['lp']['tableData']['rows']:
    h = r['landing_page_path'].split('/products/')[-1].split('/')[0].split('?')[0]
    lp[h][r['day'] + 'v'] += int(r['sessions']); lp[h][r['day'] + 'c'] += int(r['sessions_with_cart_additions'])
P('')
P('■ D. 商品ごと 0〜14時台（注文 今日／6日平均〔12/13・15〜19〕・この数以上／以下の確率）')
for n in sorted(po, key=lambda n: -(po[n][TODAY + 'o'] + sum(po[n][d + 'o'] for d in BASE) / 6)):
    o_t = po[n][TODAY + 'o']; o_b = sum(po[n][d + 'o'] for d in BASE) / 6
    if o_t == 0 and o_b < 0.5: continue
    pr = f'以上 {pois_ge(o_t, o_b):.0%}' if o_t >= o_b else f'以下 {pois_le(o_t, o_b):.0%}'
    P(f'  {n}｜{o_t}／{o_b:.1f}（{pr}）｜個数 {po[n][TODAY+"u"]}')
P('')
P('■ D2. 着いたページのカートに入れる割合 0〜14時台（来訪30以上・今日／6日）')
for h in sorted(lp, key=lambda h: -lp[h][TODAY + 'v']):
    v_t = lp[h][TODAY + 'v']; c_t = lp[h][TODAY + 'c']; v_b = sum(lp[h][d + 'v'] for d in BASE); c_b = sum(lp[h][d + 'c'] for d in BASE)
    if v_t < 30 or not v_b: continue
    exp = v_t * c_b / v_b
    P(f'  {h[:60]}｜今日 {c_t}/{v_t}（{c_t/v_t:.1%}）｜6日 {c_b/v_b:.1%}・見込み {exp:.1f}・この数以下 {pois_le(c_t, exp):.0%}')
open('today_h14_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# ---------- E. 商品ごとの粗利÷広告費（途中・売上は 0〜14時台、広告費は 15時台の途中まで） ----------
import sys; sys.path.insert(0, R + 'scripts')
import importlib.util
spec = importlib.util.spec_from_file_location('pt', R + 'scripts/product_tabs.py'); pt = importlib.util.module_from_spec(spec)
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read()
ns = {}
for name in ('COST', 'PRICE'):
    i = src.index(name + ' = {'); j = src.index('}', i); ns[name] = eval(src[i + len(name) + 3:j + 1])
COST = ns['COST']
COST.setdefault('ナノガラス脱毛パッド', 750); COST.setdefault('伸縮ガラスクリーナー', 1022)
def ckey(n):
    for k in COST:
        if n.startswith(k) or k.startswith(n): return k
    return None
CAMP = {'ナノガラス脱毛パッド': 'ナノガラス脱毛パッド', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '油膜除去＆撥水ガラスクリーナー': '油膜除去＆撥水ガラスクリーナー',
        '伸縮ガラスクリーナー': '伸縮ガラスクリーナー', 'ソーラー充電式トランクセンサーライト': 'ソーラー充電式トランクセンサーライト', '高見えレザードアポケットv2': '高見えレザードアポケット',
        'ワイド水切りワイパー': 'ワイド水切りワイパー', '4-in-1マルチクリーナー': '4-in-1マルチクリーナー', '快適マジックインソール v4': '快適マジックインソール',
        '電動スピンスクラバー': '電動スピンスクラバー', 'W固定スマホ車載ホルダー': 'W固定スマホ車載ホルダー', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム'}
spend = collections.Counter(); lpv = 0; clk = 0
for r in AT:
    spend[CAMP.get(r['adcampaign_name'], r['adcampaign_name'])] += num(r['cost']); lpv += num(r['landing_page_views']); clk += num(r['link_clicks'])
sales = collections.Counter(); units = collections.Counter()
for r in D['pd']['tableData']['rows']:
    if r['day'] != TODAY or not r['product_title'] or 'VIP' in r['product_title'] or r['product_title'] == '優先配送': continue
    n = short(r['product_title']); sales[n] += int(r['gross_sales']) + int(r['discounts']); units[n] += int(r['net_items_sold'])
P('')
P(f'■ E. 商品ごとの 粗利÷広告費（途中の目安・原価は原価表の代表値）・Meta の ページに着いた数÷クリック {lpv:.0f}/{clk:.0f} ＝ {lpv/clk:.2f}')
for n in sorted(spend, key=lambda n: -spend[n]):
    if spend[n] <= 0: continue
    k = ckey(n); c = COST.get(k, 0) if k else 0
    gp = sales[n] - c * units[n]
    P(f'  {n}｜広告費 {spend[n]:,.0f}｜{units[n]}個・実売 {sales[n]:,}｜粗利 {gp:,.0f}｜粗利÷広告費 {gp/spend[n]:.2f}' + ('' if k or n.startswith('カタログ') else '（原価なし）'))
open('today_h14_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out[out.index(next(x for x in out if x.startswith('■ E'))):]))
