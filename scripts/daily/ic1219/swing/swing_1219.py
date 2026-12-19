# 12/19 13時 ユーザー「最近悪くて急に良くなったクリーナーとか、ぶれはげしい。良い要因悪い要因、改善しなきゃならないこと、
#   特に今日・昨日・一昨日そんな売れてない商品はどうすればいい？新商品はそれなりの倍率で売れてる」
# 入力: shop_1205_1219_raw.json（pd 商品×日・u 印つき売上×日・s 広告から来た来訪×日×広告・h 時間別）
#       meta_ad_1218_1219_raw.json（広告×日 12/18〜12/19 13時ごろ）・data/daily/daily_ad.csv・daily_ad_video.csv（〜12/18）
#       原価・売価は scripts/product_tabs.py の COST・PRICE をそのまま読む（数字は写さない）
import json, csv, re, ast, collections, math, datetime
ROOT = '/home/user/LOOana'
src = open(ROOT + '/scripts/product_tabs.py', encoding='utf-8').read()
def grab(name):
    # ファイルの中の「NAME = { ... }」を、かっこの対応で切り出して読む（複数行・コメント入り）
    i = re.search(r'^' + name + r' = \{', src, re.M).end() - 1
    depth = 0; j = i; ins = None
    while True:
        ch = src[j]
        if ins:
            if ch == ins: ins = None
        elif ch in "'\"": ins = ch
        elif ch == '{': depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0: break
        j += 1
    body = re.sub(r'#[^\n]*', '', src[i:j + 1])
    return ast.literal_eval(body)
COST = grab('COST'); PRICE = grab('PRICE'); ALIAS = grab('ALIAS')
def camp(c):
    if c in ALIAS: return ALIAS[c]
    t = c.rstrip(); i = len(t)
    while i > 0 and t[i - 1] in '0123456789': i -= 1
    if 0 < i < len(t) and t[i - 1] in 'vV': return t[:i - 1].rstrip()
    return t
def short(title):
    t = re.sub(r'【[^】]*】', '', title).replace('LOOTY', '').strip()
    return t
D = json.load(open('shop_1205_1219_raw.json'))['data']
M = json.load(open('meta_ad_1218_1219_raw.json'))['data']['data'].splitlines()[1:]
num = lambda x: 0.0 if x in ('null', '', None) else float(x)
DAYS = [(datetime.date(2026, 12, 5) + datetime.timedelta(i)).isoformat() for i in range(15)]
BASE = [d for d in DAYS if '2026-12-10' <= d <= '2026-12-16']   # 比べる元 7日
# 商品×日の売上
P = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0.0, 0.0]))  # name -> day -> orders, units, net, cogs
nocost = set()
for r in D['pd']['tableData']['rows']:
    if not r['product_title']: continue
    n = short(r['product_title'])
    if 'VIP' in n or '優先配送' in n: continue
    g, dc, u = float(r['gross_sales']), float(r['discounts']), int(r['net_items_sold'])
    key = next((k for k in COST if k == n), None) or next((k for k in COST if k in n or n in k), None)
    if key is None: nocost.add(n); c = 0
    else:
        pr = PRICE.get(key)
        units = int(round(g / pr)) if pr and abs(g / pr - round(g / pr)) < 1e-6 else u
        c = units * COST[key]; u = units
    x = P[n][r['day']]; x[0] += int(r['orders']); x[1] += u; x[2] += g + dc; x[3] += c
# 広告費: 〜12/18 は daily_ad.csv、12/19 は今日の取得（12/18 も今日の取得で上書き＝確定値に近い）
A = collections.defaultdict(lambda: collections.defaultdict(float))
for r in csv.DictReader(open(ROOT + '/data/daily/daily_ad.csv', encoding='utf-8')):
    if r['date'] in DAYS and r['date'] < '2026-12-18': A[camp(r['campaign'])][r['date']] += float(r['cost'])
for l in M:
    p = [x.strip('"') for x in next(csv.reader([l.strip()]))]
    A[camp(p[1])][p[0]] += num(p[5])
def ad_for(n):
    for k in A:
        if k == n or (len(k) >= 5 and (k in n or n in k)): return k
    return None
out = []
pr = lambda *a: out.append(' '.join(str(x) for x in a))
pr('原価の表に無い商品（原価0で数えた）:', sorted(nocost))
pr('\n■ 広告を出している商品の日ごと（注文｜個数｜倍率＝粗利÷広告費）。12/19 は 0時〜13時ごろの途中')
rows = []
for n in P:
    k = ad_for(n)
    if not k: continue
    if sum(A[k][d] for d in DAYS[-3:]) <= 0: continue
    def agg(ds):
        o = sum(P[n][d][0] for d in ds); u = sum(P[n][d][1] for d in ds)
        net = sum(P[n][d][2] for d in ds); cg = sum(P[n][d][3] for d in ds); sp = sum(A[k][d] for d in ds)
        return o, u, net, cg, sp
    b = agg(BASE); bo = b[0] / 7; bs = b[4] / 7
    br = (b[2] - b[3]) / b[4] if b[4] else None
    line = f"{n}｜比べる元 12/10〜16: 1日 {bo:.1f}注文・広告費 {bs:,.0f}・倍率 {br:.2f}" if br else f"{n}｜比べる元なし"
    cells = []
    for d in DAYS[-3:]:
        o, u, net, cg, sp = agg([d])
        r_ = (net - cg) / sp if sp else None
        # 広告費からの見込みの注文（比べる元の 1円あたり注文 × その日の広告費）
        exp = (b[0] / b[4] * sp) if b[4] else None
        pz = None
        if exp:
            if o < exp: pz = sum(math.exp(-exp) * exp**i / math.factorial(i) for i in range(o + 1))
            else: pz = 1 - sum(math.exp(-exp) * exp**i / math.factorial(i) for i in range(o))
        cells.append(f"{d[5:]} {o}注文{u}個・広告費 {sp:,.0f}・倍率 {r_:.2f}" + (f"（見込み {exp:.1f}・{'以下' if o < exp else '以上'} {pz:.0%}）" if exp else '') if r_ is not None else f"{d[5:]} {o}注文{u}個・広告費0")
    o3 = agg(DAYS[-3:]); r3 = (o3[2] - o3[3]) / o3[4] if o3[4] else 0
    rows.append((r3, line, cells, o3))
for r3, line, cells, o3 in sorted(rows, key=lambda x: x[0]):
    pr(line); [pr('   ', c) for c in cells]
    pr(f"    3日（12/17〜12/19途中）: {o3[0]}注文{o3[1]}個・広告費 {o3[4]:,.0f}・倍率 {r3:.2f}・利益 {o3[2]-o3[3]-o3[4]:+,.0f}")
open('swing_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
