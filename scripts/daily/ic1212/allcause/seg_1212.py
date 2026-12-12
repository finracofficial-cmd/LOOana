# -*- coding: utf-8 -*-
"""12/12 20時台 ユーザー「内部外部で徹底的に洗い出して」。12/09・12/11 の落ち込みが、
特定の端末・ブラウザ・地域・入口・商品ページ・Meta の端末に偏っているか（＝その場所の故障など）、
どこでも同じだけ落ちたか（＝来た人の側・外の要因）を分ける。
基準＝11/27〜12/08 の12日。比べる日＝12/09・12/10・12/11・12/12（途中）。
入力: shop_split_1127_1212_raw.json（br ブラウザ・rg 地域・dv 端末・it 注文）・shop_events_lp_rs_raw.json（lp 着いたページ・rs 入口）・
      meta_device_1127_1212_raw.json（Meta 端末別）・../learn/meta_age_gender_1128_1212_raw.json"""
import json, collections, math
A = json.load(open('shop_split_1127_1212_raw.json'))['data']
B = json.load(open('shop_events_lp_rs_raw.json'))['data']
BASE = [f'2026-{m}' for m in ['11-27', '11-28', '11-29', '11-30'] + [f'12-{i:02d}' for i in range(1, 9)]]
DAYS = ['2026-12-09', '2026-12-10', '2026-12-11', '2026-12-12']
out = []
pr = lambda s: out.append(s)
I = lambda v: int(v or 0)
def table(name, rows, key, top, sess='sessions', cart='sessions_with_cart_additions', comp='sessions_that_completed_checkout', chk='sessions_that_reached_checkout'):
    g = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        k = r[key] if r[key] not in (None, '') else '（不明）'
        c = g[(r['day'], k)]
        c['s'] += I(r[sess]); c['c'] += I(r[cart]); c['p'] += I(r[comp]); c['k'] += I(r.get(chk))
    tot = collections.Counter()
    for (d, k), c in g.items():
        if d in BASE: tot[k] += c['s']
    keys = [k for k, _ in tot.most_common(top)]
    pr(f'■ {name}（基準 11/27〜12/08 の12日 ↔ 各日。カート＝カートに入れた来訪の割合・購入＝来訪あたりの購入。×は基準との比・括弧は偶然だけなら外れる確率）')
    base = {}
    for k in keys:
        b = collections.Counter()
        for d in BASE: b.update(g[(d, k)])
        base[k] = b
    for d in DAYS:
        line = []; ec = ep = oc = op = 0
        for k in keys:
            c, b = g[(d, k)], base[k]
            if b['s'] == 0 or c['s'] == 0: continue
            e_c = c['s'] * b['c'] / b['s']; e_p = c['s'] * b['p'] / b['s']
            ec += e_c; ep += e_p; oc += c['c']; op += c['p']
            line.append(f"{k} {c['s']}人 カート×{(c['c']/e_c if e_c else 0):.2f} 購入×{(c['p']/e_p if e_p else 0):.2f}")
        pr(f'  {d[5:]}: 合計 カート ×{oc/ec:.2f}・購入 ×{op/ep:.2f}（上位{len(keys)}区分を各自の基準で）')
        for l in line: pr('     ' + l)
    # 人の割合の変化（顔ぶれの分）
    for d in DAYS:
        tb = sum(base[k]['s'] for k in keys); td = sum(g[(d, k)]['s'] for k in keys)
        rate_b = sum(base[k]['p'] for k in keys) / tb
        mix = sum(g[(d, k)]['s'] / td * base[k]['p'] / base[k]['s'] for k in keys)
        pr(f'  {d[5:]} の顔ぶれの分（各区分の基準の買う割合のまま、人の割合だけ変わったら）: 購入 ×{mix / rate_b:.3f}')
    pr('')
table('ブラウザ（アプリの中のブラウザを含む）', A['br']['tableData']['rows'], 'session_device_browser', 7)
table('端末', A['dv']['tableData']['rows'], 'session_device_type', 3)
table('地域（都道府県）', A['rg']['tableData']['rows'], 'session_region', 12, chk=None)
table('入口', B['rs']['tableData']['rows'], 'referrer_source', 5)
table('着いたページ', B['lp']['tableData']['rows'], 'landing_page_path', 12)
# Meta 端末
md = json.load(open('meta_device_1127_1212_raw.json'))['data']['data'].splitlines()[1:]
g = collections.defaultdict(lambda: [0, 0, 0])
for l in md:
    f = l.strip().split(',')
    v = lambda x: 0 if x in ('null', '') else float(x)
    k = f[1] if f[1] in ('iphone', 'android_smartphone') else 'その他'
    t = g[(f[0], k)]; t[0] += v(f[4]); t[1] += v(f[5]); t[2] += v(f[6])
pr('■ Meta の端末別（クリックあたりのカート・購入。Meta が数えた数字）')
for k in ('iphone', 'android_smartphone'):
    b = [sum(g[(d, k)][i] for d in BASE) for i in range(3)]
    s = f'  {k}: 基準 カート {b[1]/b[0]:.1%}・購入 {b[2]/b[0]:.2%}'
    for d in DAYS:
        c = g[(d, k)]
        s += f"｜{d[5:]} {c[1]/c[0]:.1%}・{c[2]/c[0]:.2%}（×{(c[2]/c[0])/(b[2]/b[0]):.2f}）"
    pr(s)
pr('')
open('seg_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
