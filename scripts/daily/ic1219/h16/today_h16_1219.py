# 12/19 16時 ユーザー「今時点のパフォーマンスも評価してこれまでダメで今日上がった理由とかそうでない理由とか商品毎に。
# このサイトをもっと儲けるための打ち手を考えたいので。あとは広告の消化どう？もう枯れてるとかない？」
# 入力: shop_h16_1219_raw.json（店全体・今日の時間別と過去21日の 0〜15時台）・prod_h15_1212_1219_raw.json（商品×日・0〜15時台）
#       lp_h15_1212_1219_raw.json（着いたページ×日・0〜15時台）・meta_hourly_1205_1219_raw.json（アカウントの時間別）
#       meta_ads_today_1219_raw.json（今日の広告ごと）・meta_reach_1205_1211 / 1212_1218（広告セットの到達）
#       data/budget-snapshots.csv・data/daily/daily_ad_video.csv
import json, re, csv, math, collections, statistics as st, datetime as dt
R = '/home/user/LOOana/'
out = []
def P(*a): out.append(' '.join(str(x) for x in a))
def pois_le(k, m): return sum(math.exp(-m) * m**i / math.factorial(i) for i in range(int(k) + 1))
def pois_ge(k, m): return 1 - pois_le(k - 1, m) if k > 0 else 1.0
def rows(f, key): return json.load(open(f))['data'][key]['tableData']['rows']
def short(t):
    t = re.sub(r'【[^】]*】', '', t or ''); return t.replace('LOOTY', '').strip()
def meta(f):
    L = json.load(open(f))['data']['data'].splitlines()
    hdr = L[0][L[0].index('{') + 1:L[0].index('}')].split(',')
    return [dict(zip(hdr, next(csv.reader([l.strip()])))) for l in L[1:]]
def num(x):
    try: return float(x)
    except: return 0.0
TODAY = '2026-12-19'
# ---------- A. 店全体（0〜15時台・過去21日） ----------
S = json.load(open('shop_h16_1219_raw.json'))['data']
hs = {r['day']: r for r in S['hist']['tableData']['rows']}
ho = {r['day']: r for r in S['histo']['tableData']['rows']}
ts = collections.Counter(); 
for r in S['s']['tableData']['rows']:
    for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'): ts[k] += int(r[k])
to = collections.Counter()
for r in S['o']['tableData']['rows']:
    for k in ('orders', 'gross_sales', 'discounts'): to[k] += int(r[k])
past = sorted(d for d in hs if d < TODAY)[-21:]
P('■ A. 店全体 0〜15時台（今日 ↔ 過去21日の同じ時刻・' + past[0] + '〜' + past[-1] + '）')
def line(d, s, o):
    v = int(s['sessions']); c = int(s['sessions_with_cart_additions']); rc = int(s['sessions_that_reached_checkout']); cc = int(s['sessions_that_completed_checkout'])
    return v, c, rc, cc, int(o['orders']), int(o['gross_sales']) + int(o['discounts'])
H = {d: line(d, hs[d], ho[d]) for d in past}
T = (ts['sessions'], ts['sessions_with_cart_additions'], ts['sessions_that_reached_checkout'], ts['sessions_that_completed_checkout'], to['orders'], to['gross_sales'] + to['discounts'])
def rank(val, arr): return sum(1 for a in arr if a < val)
names = ['来訪', 'カート', '決済画面', '完了', '注文', '実売']
for i, n in enumerate(names):
    arr = [H[d][i] for d in past]
    P(f'  {n}: 今日 {T[i]:,}｜21日 {min(arr):,}〜{max(arr):,}・真ん中 {st.median(arr):,.0f}・今日より少ない日 {rank(T[i], arr)}/21')
cr = [H[d][1] / H[d][0] for d in past]; cv = [H[d][4] / H[d][0] for d in past]; cp = [H[d][3] / H[d][2] for d in past]
P(f'  カートに入れる割合: 今日 {T[1]/T[0]:.2%}｜{min(cr):.2%}〜{max(cr):.2%}・真ん中 {st.median(cr):.2%}・低い日 {rank(T[1]/T[0], cr)}/21')
P(f'  来訪あたり注文: 今日 {T[4]/T[0]:.2%}｜{min(cv):.2%}〜{max(cv):.2%}・真ん中 {st.median(cv):.2%}・低い日 {rank(T[4]/T[0], cv)}/21')
P(f'  決済画面からの完了: 今日 {T[3]/T[2]:.1%}｜{min(cp):.1%}〜{max(cp):.1%}・真ん中 {st.median(cp):.1%}')
pc = sum(H[d][4] for d in past) / sum(H[d][0] for d in past); m = T[0] * pc
P(f'  来訪×過去21日の割合 {pc:.2%} ＝ 見込み {m:.1f}件 → 実際 {T[4]}（この数以上 {pois_ge(T[4], m):.1%}）・来訪×3% ＝ {T[0]*0.03:.1f}（幅 {T[0]*0.03-2*math.sqrt(T[0]*0.03):.0f}〜{T[0]*0.03+2*math.sqrt(T[0]*0.03):.0f}）')
last3 = ['2026-12-16', '2026-12-17', '2026-12-18']
for d in last3 + [TODAY]:
    x = H.get(d, T)
    P(f'    {d[5:]}: 来訪 {x[0]:,}・カート {x[1]}（{x[1]/x[0]:.2%}）・決済画面 {x[2]}→完了 {x[3]}・注文 {x[4]}（{x[4]/x[0]:.2%}）')
# 時間別（今日）
P('  今日の時間別（来訪｜カート｜注文）: ' + ' '.join(f"{int(r['hour_of_day'])}時 {r['sessions']}｜{r['sessions_with_cart_additions']}" for r in sorted(S['s']['tableData']['rows'], key=lambda r: int(r['hour_of_day']))))
oh = {int(r['hour_of_day']): int(r['orders']) for r in S['o']['tableData']['rows']}
P('  時間別の注文: ' + ' '.join(f'{h}時 {oh.get(h,0)}' for h in range(16)))
# ---------- B. 広告の消化（アカウント・時間別） ----------
MH = meta('meta_hourly_1205_1219_raw.json')
sp = collections.defaultdict(lambda: [0.0] * 24); im = collections.defaultdict(lambda: [0.0] * 24); cl = collections.defaultdict(lambda: [0.0] * 24)
for r in MH:
    h = int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2])
    sp[r['date']][h] += num(r['cost']); im[r['date']][h] += num(r['impressions']); cl[r['date']][h] += num(r['link_clicks'])
# 日予算（budget-snapshots を日付順に再生し、その日の最後の状態の合計）
B = collections.OrderedDict(); state = {}
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    sd = r['snapshot_date']; base = sd[:10]
    if sd == base and base not in B: state = {}
    state[(r['campaign'], r['adset'])] = num(r['daily_budget'])
    B[base] = sum(state.values())
P('')
P('■ B. 広告の消化（Meta・アカウント）')
P('  日｜日予算（その日の終わり）｜0〜15時台の広告費（予算比）｜終日の広告費（予算比）｜0〜15時台の 1,000回見せる値段・クリック率・1人呼ぶ値段')
days = sorted(sp)
for d in days:
    s15 = sum(sp[d][:16]); sall = sum(sp[d]); i15 = sum(im[d][:16]); c15 = sum(cl[d][:16]); b = B.get(d, 0)
    full = '—' if d == TODAY else f'{sall:,.0f}（{sall/b:.0%}）'
    P(f'  {d[5:]}｜{b:,.0f}｜{s15:,.0f}（{s15/b:.0%}）｜{full}｜{s15/i15*1000:,.0f}円・{c15/i15:.2%}・{s15/c15:.0f}円')
s_today = sum(sp[TODAY][:16]); b_today = 147000
pastd = [d for d in days if d != TODAY and d != '2026-12-14']
shares = [sum(sp[d][:16]) / B[d] for d in pastd]
P(f'  今日 0〜15時台 {s_today:,.0f}円 ÷ 日予算 {b_today:,} ＝ {s_today/b_today:.0%}（12/05〜12/18〔12/14 を除く〕の同じ時刻 {min(shares):.0%}〜{max(shares):.0%}・真ん中 {st.median(shares):.0%}）')
alls = [sum(sp[d]) / B[d] for d in pastd]
P(f'  終日の消化（広告費÷日予算）: 12/05〜12/18〔12/14 を除く〕{min(alls):.0%}〜{max(alls):.0%}・真ん中 {st.median(alls):.0%}')
w1 = [d for d in pastd if d <= '2026-12-11']; w2 = [d for d in pastd if d >= '2026-12-12']
for nm, ws in (('12/05〜12/11', w1), ('12/12〜12/18（12/14 除く）', w2)):
    s = sum(sum(sp[d]) for d in ws); b = sum(B[d] for d in ws); i = sum(sum(im[d]) for d in ws); c = sum(sum(cl[d]) for d in ws)
    P(f'    {nm}: 広告費/日 {s/len(ws):,.0f}・日予算/日 {b/len(ws):,.0f}・消化 {s/b:.0%}・1,000回 {s/i*1000:,.0f}円・クリック率 {c/i:.2%}・1人 {s/c:.0f}円')
# ---------- C. 商品ごと（0〜15時台） ----------
PD = rows('prod_h15_1212_1219_raw.json', 'pd')
po = collections.defaultdict(lambda: collections.Counter())
for r in PD:
    if not r['product_title'] or 'VIP' in r['product_title'] or r['product_title'] == '優先配送': continue
    n = short(r['product_title']); po[n][r['day'] + 'o'] += int(r['orders']); po[n][r['day'] + 'u'] += int(r['net_items_sold'])
BASE = ['2026-12-12', '2026-12-13', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18']   # 12/14 は Meta の障害で除く
HANDLE = {'washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush': '伸縮ガラスクリーナー',
          'portable-small-wireless-mini-dust-blower': '4-in-1マルチクリーナー', 'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket': 'W固定スマホ車載ホルダー',
          'high-end-nose-massager-white': 'スマートノーズEMS美顔器', 'soft-silicone-car-squeegee-integrated-windshield-glass-scraper-tool-scratch-free-paint-safe-auto-washing-accessory-for-home-use': 'ワイド水切りワイパー',
          'soft-super-sports-shock-absorption-sweat-absorbent-sockliner-with-massage-function': '快適マジックインソール', 'car-day-and-night-sun-goggles': '2WAY防眩サンバイザー',
          'waterproof-film-for-car-rearview-mirror': 'クリアビューレインガードフィルム', 'car-phone-holder-in-car-dashboard': '360°マルチクリップ車載スマホホルダー',
          'vehicle-mounted-storage-of-car-door-storage-box': '高見えレザードアポケット', 'thickened-magic-cleaning-cloth-microfiber-surface-instant-polishing-household-cleaning-cloth-for-glass-windows-mirrors-car-kitchen-gadgets': 'クリア仕上げガラスクロス',
          'outdoor-warming-heated-blanket-shawl': '3WAY着る電気ブランケット', 'solar-powered-auto-sensor-trunk-light-high-brightness-led-cargo-lamp-universal-car-rear-modification-lighting': 'ソーラー充電式トランクセンサーライト',
          'anti-freeze-glass-oil-film-strong-and-effective': '油膜除去＆撥水ガラスクリーナー', 'small-portable-mini-sealing-machine-heat-seal-food-hand-press-snack-plastic-bag': 'ポータブルヒートシーラー'}
lp = collections.defaultdict(lambda: collections.Counter())
for r in rows('lp_h15_1212_1219_raw.json', 'lp'):
    h = r['landing_page_path'].split('/products/')[-1].split('/')[0].split('?')[0]
    if h in HANDLE:
        n = HANDLE[h]; lp[n][r['day'] + 'v'] += int(r['sessions']); lp[n][r['day'] + 'c'] += int(r['sessions_with_cart_additions'])
def camp2prod(c):
    c = re.sub(r'\s*[vV]\d+(-\d+)?$', '', c).strip()
    return {'スマートノーズEMS美顔器': 'スマートノーズEMS美顔器'}.get(c, c)
AT = meta('meta_ads_today_1219_raw.json')
mt = collections.defaultdict(lambda: collections.Counter())
for r in AT:
    n = camp2prod(r['adcampaign_name']); mt[n]['cost'] += num(r['cost']); mt[n]['imp'] += num(r['impressions']); mt[n]['clk'] += num(r['link_clicks'])
m7 = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if '2026-12-12' <= r['date'] <= '2026-12-18' and r['date'] != '2026-12-14':
        n = camp2prod(r['campaign']); m7[n]['cost'] += num(r['cost']); m7[n]['imp'] += num(r['imp']); m7[n]['clk'] += num(r['link_clicks'])
P('')
P('■ C. 商品ごと 0〜15時台（今日 ↔ 12/12〜12/18 の6日〔12/14 を除く〕の同じ時刻の平均・直近3日 12/16〜18 の平均）')
P('  商品｜注文 今日／6日平均／直近3日平均（今日の数以上・以下の確率）｜個数 今日／6日平均｜着いたページのカート率 今日／6日／直近3日（来訪）｜今日の広告費・1人呼ぶ値段（12/12〜18 終日の1人）')
allp = sorted(set(po) | set(mt), key=lambda n: -(po[n][TODAY + 'o'] + sum(po[n][d + 'o'] for d in BASE) / 6))
for n in allp:
    o_t = po[n][TODAY + 'o']; o_b = sum(po[n][d + 'o'] for d in BASE) / 6; o_3 = sum(po[n][d + 'o'] for d in last3) / 3
    u_t = po[n][TODAY + 'u']; u_b = sum(po[n][d + 'u'] for d in BASE) / 6
    if o_t == 0 and o_b < 0.5 and mt[n]['cost'] == 0: continue
    prob = f'以上 {pois_ge(o_t, o_b):.0%}' if o_t >= o_b else f'以下 {pois_le(o_t, o_b):.0%}'
    v_t = lp[n][TODAY + 'v']; c_t = lp[n][TODAY + 'c']; v_b = sum(lp[n][d + 'v'] for d in BASE); c_b = sum(lp[n][d + 'c'] for d in BASE)
    v_3 = sum(lp[n][d + 'v'] for d in last3); c_3 = sum(lp[n][d + 'c'] for d in last3)
    cart = f'{c_t/v_t:.1%}（{v_t}）／{c_b/v_b:.1%}／{c_3/v_3:.1%}' if v_t and v_b and v_3 else '—'
    ad = f"{mt[n]['cost']:,.0f}円・{mt[n]['cost']/mt[n]['clk']:.0f}円" if mt[n]['clk'] else ('—' if not mt[n]['cost'] else f"{mt[n]['cost']:,.0f}円・クリック0")
    ad7 = f"（{m7[n]['cost']/m7[n]['clk']:.0f}円）" if m7[n]['clk'] else ''
    P(f'  {n}｜{o_t}／{o_b:.1f}／{o_3:.1f}（{prob}）｜{u_t}／{u_b:.1f}｜{cart}｜{ad}{ad7}')
# ---------- D. 枯れていないか（広告セットの到達） ----------
def reach(f):
    d = {}
    for r in meta(f): d[(r['adcampaign_name'], r['adset_name'])] = r
    return d
R1 = reach('meta_reach_1205_1211_raw.json'); R2 = reach('meta_reach_1212_1218_raw.json')
P('')
P('■ D. 広告セットごとの届き方（7日 12/05〜11 → 12/12〜18・12/14 の障害を含む）')
P('  広告セット｜届いた人（7日・重なりなし）｜1人あたりの表示回数｜1,000回見せる値段｜クリック率｜1人呼ぶ値段｜1,000回のうち新しく届いた人')
for k in sorted(R2, key=lambda k: -num(R2[k]['cost'])):
    b = R2[k]
    if num(b['cost']) < 20000: continue
    a = R1.get(k)
    def f(r): 
        rc, i, c, k_ = num(r['reach']), num(r['impressions']), num(r['cost']), num(r['link_clicks'])
        return rc, i / rc, c / i * 1000, k_ / i, c / k_, rc / i * 1000
    y = f(b)
    if a and num(a['cost']) > 0:
        x = f(a)
        P(f'  {k[1]}｜{x[0]:,.0f} → {y[0]:,.0f}｜{x[1]:.2f} → {y[1]:.2f}｜{x[2]:,.0f} → {y[2]:,.0f}円｜{x[3]:.2%} → {y[3]:.2%}｜{x[4]:.0f} → {y[4]:.0f}円｜{x[5]:.0f} → {y[5]:.0f}人')
    else:
        P(f'  {k[1]}｜（新）{y[0]:,.0f}｜{y[1]:.2f}｜{y[2]:,.0f}円｜{y[3]:.2%}｜{y[4]:.0f}円｜{y[5]:.0f}人')
open('today_h16_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
