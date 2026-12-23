# -*- coding: utf-8 -*-
"""12/23 16時台 ユーザー「CVR の原因を深く分析して・モールにお客さんを取られている？・今日の午後は何%？」"""
import json, math, datetime as dt, collections
D = json.load(open('shop_hours_raw.json'))['data']
L = json.load(open('shop_lp_raw.json'))['data']
out = []; P = lambda *a: out.append(' '.join(str(x) for x in a))
H = {}
for k in ('h2', 'h1'):
    for r in D[k]['tableData']['rows']:
        s = int(r['sessions']); H[(r['day'][:10], int(r['hour_of_day']))] = (s, int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout']), round(s*float(r['bounce_rate'] or 0)))
HOL = {'2026-11-03', '2026-11-23'}
def wk(d): return dt.date.fromisoformat(d).weekday() < 5 and d not in HOL
def days(a, b, f=lambda d: True):
    x, e = dt.date.fromisoformat(a), dt.date.fromisoformat(b); o = []
    while x <= e:
        s = x.isoformat()
        if s != '2026-12-14' and f(s): o.append(s)
        x += dt.timedelta(1)
    return o
def S(ds, hs=range(24)):
    t = [0]*5
    for d in ds:
        for h in hs:
            for i, v in enumerate(H.get((d, h), (0,)*5)): t[i] += v
    return t
le = lambda k, m: sum(math.exp(-m + i*math.log(m) - math.lgamma(i+1)) for i in range(k+1)) if m > 0 else 1.0
def row(n, t, base=None):
    s, c, k, o, b = t
    if not s: return f'  {n}: 来訪 0'
    x = f'  {n}: 来訪 {s:,}｜見た {1-b/s:.1%}｜カート {c}（{c/s:.2%}）｜カート÷見た {c/max(1,s-b):.0%}｜決済画面→購入 {o/max(1,k):.0%}｜購入 {o}（CVR {o/s:.2%}）'
    if base:
        m = s*base[3]/base[0]; mc = s*base[1]/base[0]
        x += f'｜見込み 購入 {m:.1f}（この数以下 {le(o,m):.0%}・以上 {1-(le(o-1,m) if o else 0):.0%}）カート {mc:.1f}（以下 {le(c,mc):.0%}・以上 {1-(le(c-1,mc) if c else 0):.0%}）'
    return x
W0, W1, W2 = days('2026-11-30', '2026-12-11', wk), days('2026-12-15', '2026-12-18', wk), ['2026-12-21', '2026-12-22', '2026-12-23']
WN = days('2026-11-04', '2026-11-27', wk)
last = max(h for (d, h) in H if d == '2026-12-23')
P('検算 12/22 の来訪', S(['2026-12-22'])[0], '・今日の最後の時間', last)
P('\n■ ① 今日の時間帯ごと（同じ時間の 11/30〜12/11・12/15〜18 の平日 13日と比べた）')
B = W0+W1
for n, hs in (('0〜11時台', range(12)), ('12〜15時台', range(12, 16)), ('12時〜今', range(12, last+1)), ('0時〜今', range(last+1))):
    b = S(B, [h for h in hs if h < 16] if n != '0〜11時台' else hs)
    P(row('今日 '+n, S(['2026-12-23'], hs), b)); P(row('　平日13日', b))
    for d in W1+['2026-12-21', '2026-12-22']: P(row('　'+d[5:], S([d], hs)))
P('  1時間ごと:', '・'.join(f"{h}時 {H[('2026-12-23',h)][0]}人/{H[('2026-12-23',h)][1]}/{H[('2026-12-23',h)][3]}" for h in range(last+1) if ('2026-12-23', h) in H))
P('\n■ ② この3日を時間帯で分ける（見込み＝平日13日の同じ時間のCVR）')
for n, hs in (('朝 0〜8時台', range(9)), ('午前 9〜11', range(9, 12)), ('昼 12〜15', range(12, 16)), ('夕 16〜19', range(16, 20)), ('夜 20〜23', range(20, 24))):
    b = S(B, hs)
    P(row(n+' 3日', S(W2 if hs.stop <= 16 else W2[:2], hs), b))
    for d in W2:
        if d == '2026-12-23' and hs.start > 15: continue
        P(row('　'+d[5:], S([d], hs), b))
P('\n■ ③ どの段で落ちたか（平日の終日・今日は途中）')
for n, ds in (('11/4〜27 平日', WN), ('11/30〜12/11 平日', W0), ('12/15〜18 平日', W1), ('この3日', W2), ('12/19〜20 土日', ['2026-12-19', '2026-12-20'])): P(row(n, S(ds)))
a, b = S(W1), S(W2)
def parts(t): s, c, k, o, bo = t; return [1-bo/s, c/(s-bo), k/c, o/k]
pa, pb = parts(a), parts(b); tot = sum(math.log(y/x) for x, y in zip(pa, pb))
P('  12/15〜18 → 3日 の CVR 比 ×%.2f ＝ ' % math.exp(tot) + '・'.join(f'{n} ×{y/x:.2f}' for n, x, y in zip(('ページを見る', '見た人がカートに入れる', 'カート→決済画面', '決済画面→購入'), pa, pb)))
P('\n■ ④ モールのセールで取られた？ — 予想と実際')
P('  Amazon クリスマスSale 12/17 9:00〜12/23・楽天大感謝祭 12/19 20:00〜12/24 1:59・Yahoo 12/18〜12/21')
for n, ds in (('セール前 平日 12/15〜16', ['2026-12-15', '2026-12-16']), ('セール中 平日 12/17〜18', ['2026-12-17', '2026-12-18']), ('セール中 土日 12/19〜20', ['2026-12-19', '2026-12-20']), ('セール中 平日 12/21〜22', W2[:2]), ('セール中 今日', W2[2:]), ('前の土日 12/12〜13', ['2026-12-12', '2026-12-13']), ('その前の土日 12/5〜6', ['2026-12-05', '2026-12-06'])): P(row(n, S(ds)))
P('  夜（20〜23時台＝モールの買い物が多い時間という見立て）:')
for d in ('2026-12-17', '2026-12-18', '2026-12-19', '2026-12-20', '2026-12-21', '2026-12-22'): P(row('　'+d[5:]+' 夜', S([d], range(20, 24)), S(B[:-2], range(20, 24))))
P('  週ごと 平日の「見たのに入れずに帰った」割合（比べて帰る人が増えたなら上がる）')
for a_, b_ in (('2026-11-02', '2026-11-06'), ('2026-11-09', '2026-11-13'), ('2026-11-16', '2026-11-20'), ('2026-11-24', '2026-11-27'), ('2026-11-30', '2026-12-04'), ('2026-12-07', '2026-12-11'), ('2026-12-15', '2026-12-18'), ('2026-12-21', '2026-12-22'), ('2026-12-23', '2026-12-23')):
    t = S(days(a_, b_, wk)); P(f"    {a_[5:]}〜{b_[5:]}: 来訪 {t[0]:,}｜すぐ帰った {t[4]/t[0]:.1%}｜見て入れず {(t[0]-t[4]-t[1])/t[0]:.1%}｜カート {t[1]/t[0]:.1%}｜CVR {t[3]/t[0]:.2%}")
P('  買った人のうち、前の日までに初めて来ていた人（比べてから戻って買った人）')
J = {}
for f in ('journey_a_raw.json', 'journey_b_raw.json'):
    for k, v in json.load(open(f))['data'].items(): J['2026-'+k[1:3]+'-'+k[3:]] = [(n['customerJourneySummary']['daysToConversion'], n['customerJourneySummary']['momentsCount']['count']) for n in v['nodes'] if n['customerJourneySummary'] and n['customerJourneySummary']['daysToConversion']]
for n, ds in (('12/1〜3', [d for d in J if d <= '2026-12-03']), ('12/15〜18', W1), ('12/19〜20', ['2026-12-19', '2026-12-20']), ('この3日', W2)):
    x = [y for d in ds for y in J[d]]; m = sum(y[0] > 1 for y in x)
    P(f"    {n}: 注文 {len(x)}（1日 {len(x)/len(ds):.0f}）｜前の日までに来ていた {m}（{m/len(x):.0%}・1日 {m/len(ds):.1f}件）｜その日に来て買った 1日 {(len(x)-m)/len(ds):.1f}件")
P('\n■ ⑤ 着いたページごと（見込み＝12/15〜18 のそのページの割合）')
def lp(k): return {r['landing_page_path']: (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout']), round(int(r['sessions'])*float(r['bounce_rate']))) for r in L[k]['tableData']['rows']}
w0, w1, w2, am, pm = (lp(k) for k in ('w0', 'w1', 'w2', 'am', 'pm'))
N = {'washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド', 'vacuum-adsorption': 'W固定スマホ車載ホルダー', 'portable-small-wireless': '4-in-1マルチクリーナー', 'high-end-nose': 'スマートノーズEMS美顔器', 'nano-fine-fiber': '伸縮ガラスクリーナー', 'anti-freeze-glass': '油膜除去＆撥水ガラスクリーナー', 'solar-powered': 'ソーラー充電式トランクセンサーライト', 'soft-silicone': 'ワイド水切りワイパー', 'car-day-and-night': '2WAY防眩サンバイザー'}
def nm(p):
    for k, v in N.items():
        if k in p: return v
    return p.replace('/products/', '')[:44]
q = lambda t: f'{t[0]:,}人｜見た {1-t[4]/t[0]:.0%}｜カート {t[1]/t[0]:.1%}｜CVR {t[3]/t[0]:.1%}（{t[3]}）' if t and t[0] else '-'
for p, t in list(w2.items())[:16]:
    b = w1.get(p); e = f"｜見込み {t[0]*b[3]/b[0]:.1f}→{t[3]}・カート {t[0]*b[1]/b[0]:.1f}→{t[1]}" if b else ''
    P(f"  {nm(p)}\n     11/30〜12/11(土日込み) {q(w0.get(p))}\n     12/15〜18 {q(b)}\n     3日 {q(t)}{e}\n     今日 午前 {q(am.get(p))}／12時〜 {q(pm.get(p))}")
open('cvrdeep_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
