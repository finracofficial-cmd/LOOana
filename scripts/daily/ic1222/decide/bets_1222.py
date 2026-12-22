# -*- coding: utf-8 -*-
"""12/22 17時台 ユーザー「あなたならこのサイトをもっと儲ける為に何をどうするの？ちゃんと決めて欲しい」
① 10/1 以降に賭けたもの（新商品・出し直し）が、1本あたりいくら儲けたか（出した日〜12/21・利益＝売上−原価−その商品の広告費。カタログ全部（テスト）の広告費は配らない）
② 7日の倍率が 1.0 を割っている商品を持ち続けた広告費
入力: w1221.py（data/daily）・daily_ad_video.csv・data/relaunch-log.csv。種類の分け方は winners_1213.py と同じ（Claude の判断）。"""
import io, contextlib, csv, collections, re, statistics as st
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1221.py').read(), g)
A, ALLD, agg, WIN, S, MAP, MULTI = (g[k] for k in ('A', 'ALLD', 'agg', 'WIN', 'S', 'MAP', 'MULTI'))
assert ALLD[-1] == '2026-12-21'
_qty = g['qty']; FB = collections.Counter()
def _qty2(n, days, key):
    try: return _qty(n, days, key)
    except AssertionError:
        if n not in g['VARC']: raise
        gg = sum(S[n][d][0] for d in days if d in S[n]); q = round(gg / g['PRICE'][n]); FB[n] += 1
        return q, q * g['COST'].get(n, g['VARC'][n][0])
g['qty'] = _qty2
src = open('scripts/daily/ic1213/winners/winners_1213.py', encoding='utf-8').read()
i = src.index('for k, xs in {'); j = src.index('miss = sorted')
KIND = {}; exec(src[i:j])
KIND.update({'油膜除去＆撥水ガラスクリーナー': '車まわり', 'ソーラー充電式トランクセンサーライト': '車まわり', '車用ヒートシートクッション': '車まわり', '高級車用ヘッドレスト＆腰用サポート': '車まわり',
             '伸縮式2WAY洗車モップ': '車まわり', '電動スピンスクラバー': '家・掃除の道具', '静電気ペット毛取りグローブ': 'その他', 'ホットビューラー': '美容・身だしなみ'})
camps = lambda x: MULTI[x] if x in MULTI else (MAP.get(x, x),)
CD = collections.defaultdict(dict)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    CD[r['campaign']][r['date']] = CD[r['campaign']].get(r['date'], 0) + float(r['cost'])
PROD = (set(S) | set(MAP) | set(MULTI)) - {'優先配送', ''}
out = []
def P(s=''): print(s); out.append(s)
def prof(x, days):
    k = 'b' + x + days[0] + days[-1]; WIN[k] = days
    N, DC, Q, K = agg(days, k); ad = A(days, x)
    return N.get(x, 0) - K.get(x, 0) - ad, ad, (N.get(x, 0) - K.get(x, 0)) / ad if ad else None
rows = []
for x in sorted(PROD):
    dd = sorted({d for c in camps(x) for d, v in CD.get(c, {}).items() if v > 0})
    if not dd: continue
    if dd[0] >= '2026-10-01':
        days = [d for d in ALLD if d >= dd[0]]; p, ad, r = prof(x, days)
        nd = len([d for d in dd]); act = [d for d in days]
        rows.append((dd[0], x, KIND.get(x, '？'), p, ad, r, nd, dd[-1]))
rows.sort()
P('■ ① 10/1 以降に初めて広告を出した新商品（出した日〜12/21 の利益）')
for r in rows: P(f"  {r[0]}｜{r[1]}｜{r[2]}｜利益 {r[3]:+,.0f}｜広告費 {r[4]:,.0f}｜倍率 {r[5]:.2f}｜広告を出した日 {r[6]}（最後 {r[7]}）")
def summ(lab, rs):
    if not rs: return
    t = sum(r[3] for r in rs); w = [r for r in rs if r[3] >= 50000]; l = [r for r in rs if r[3] < 0]
    P(f"  {lab}: {len(rs)}本｜合計 {t:+,.0f}｜1本あたり {t/len(rs):+,.0f}｜5万円以上 {len(w)}本（{'・'.join(r[1] for r in w)}）｜赤字 {len(l)}本 {sum(r[3] for r in l):+,.0f}｜広告費 {sum(r[4] for r in rs):,.0f}")
P(); P('  まとめ')
for a, b in (('2026-10-01', '2026-11-10'), ('2026-11-11', '2026-12-21'), ('2026-10-01', '2026-12-21')):
    rs = [r for r in rows if a <= r[0] <= b]
    P(f'  ── {a[5:]}〜{b[5:]} に出した分'); summ('全部', rs); summ('車まわり', [r for r in rs if r[2] == '車まわり']); summ('車まわり以外', [r for r in rs if r[2] != '車まわり'])
P(); P('■ ② 出し直し（10/1 以降・名前に v2〜v5 が付いたキャンペーン。そのキャンペーンに広告費があった日の商品の利益）')
RL = []
for x, cs in MULTI.items():
    for c in cs:
        if not re.search(r'[vV]\d$', c.strip()): continue
        dd = sorted(d for d, v in CD.get(c, {}).items() if v > 0)
        if not dd or dd[0] < '2026-10-01': continue
        days = [d for d in ALLD if dd[0] <= d <= dd[-1]]; p, ad, r = prof(x, days); RL.append((dd[0], c, KIND.get(x, '？'), p, ad, r or 0, len(days), dd[-1]))
for c in ('スマートノーズEMS美顔器v2',):
    pass
RL.sort()
for r in RL: P(f"  {r[0]}〜{r[7]}｜{r[1]}｜利益 {r[3]:+,.0f}｜広告費 {r[4]:,.0f}｜倍率 {r[5]:.2f}｜{r[6]}日")
t = sum(r[3] for r in RL); P(f"  合計 {len(RL)}本 {t:+,.0f}｜1本あたり {t/len(RL):+,.0f}")
P(); P('■ ③ 7日の倍率が 1.0 を割った商品を、翌日も出し続けた分（11/20〜12/20 の朝・出して10日以内も含む）')
tot = collections.defaultdict(lambda: [0, 0.0, 0.0])
for i in range(ALLD.index('2026-11-20'), len(ALLD)):
    w = ALLD[i-7:i]; d = [ALLD[i]]
    for x in PROD:
        aw = A(w, x)
        if aw < 14000: continue
        ad = A(d, x)
        if ad < 1000: continue
        p7, a7, r7 = prof(x, w); p1, a1, r1 = prof(x, d)
        b = '1.0 未満' if r7 < 1.0 else '1.0〜1.25' if r7 < 1.25 else '1.25〜1.5' if r7 < 1.5 else '1.5 以上'
        t = tot[b]; t[0] += 1; t[1] += ad; t[2] += p1
for b in ('1.0 未満', '1.0〜1.25', '1.25〜1.5', '1.5 以上'):
    n, ad, p = tot[b]; P(f"  前の7日が {b}: のべ {n}日｜広告費 {ad:,.0f}｜その日の利益 {p:+,.0f}｜広告費1万円あたり {p/ad*10000:+,.0f}円｜倍率 {1+p/ad:.2f}")
P(f'（1つの原価で数えた回数: {dict(FB)}）')
open('scripts/daily/ic1222/decide/bets_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
