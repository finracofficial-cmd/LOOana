# -*- coding: utf-8 -*-
"""12/23 17時台 ユーザー「売れる商品と売れてない商品の違いは何か。分析して整理すれば次に活かせる」
6/29 以降に初めて出した商品（最初の14日・100クリック以上）を、出す前に分かる条件で分けて、来た100人の個数・1人呼ぶ値段・いまの値段に置き直した倍率を並べる。"""
import statistics as st, collections, io, contextlib
src = open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/ctrcvr_1223.py', encoding='utf-8').read()
src = src[:src.index("open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/ctrcvr_1223.txt'")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
out = []
def Q(s=''): print(s); out.append(s)
NOW = 106  # 12/15〜21 の1人呼ぶ値段
# 1個の売上（値引後）・原価率は最初の14日の実績から
for r in R2:
    dd = [d for d in ALLD if d >= r['first']][:14]; N, DC, U, K = tot(dd); x = r['x']
    r['up'] = N[x]/U[x] if U.get(x) else 0; r['cr'] = K[x]/N[x] if N.get(x) else 0; r['g1'] = (N[x]-K[x])/U[x] if U.get(x) else 0
    r['now'] = r['gpc']/NOW
Q(f'対象 {len(R2)}本（最初の14日・100クリック以上）。「いま」＝来た1人から残る粗利 ÷ 106円（12/15〜21 の1人呼ぶ値段）')
def line(n, rs):
    if not rs: Q(f'  {n}: 0本'); return
    m = lambda k: st.median(r[k] for r in rs)
    Q(f"  {n}: {len(rs)}本｜1日1万円の週あり {sum(r['nh']>=1 for r in rs)}（{sum(r['nh']>=1 for r in rs)/len(rs):.0%}）｜最初の14日 1.25以上 {sum(r['rat']>=1.25 for r in rs)}｜いまの値段なら 1.25以上 {sum(r['now']>=1.25 for r in rs)}（{sum(r['now']>=1.25 for r in rs)/len(rs):.0%}）｜来た100人 {m('u100'):.1f}個・1個の粗利 {m('g1'):,.0f}円・残る粗利 {m('gpc'):.0f}円")
Q('\n■ 出す前に分かること、1つずつ')
CAR = lambda r: r['kind'] == '車まわり'
line('車まわり', [r for r in R2 if CAR(r)]); line('車以外', [r for r in R2 if not CAR(r)])
line('1個の売上 4,400円未満', [r for r in R2 if r['up'] < 4400]); line('4,400円以上', [r for r in R2 if r['up'] >= 4400])
line('原価率 27%以下', [r for r in R2 if r['cr'] <= .27]); line('27%超', [r for r in R2 if r['cr'] > .27])
WASH = {'伸縮ガラスクリーナー','伸縮ワックス洗車ブラシ','ワイド水切りワイパー','クリアビューレインガードフィルム','油膜除去＆撥水ガラスクリーナー','2WAY防眩サンバイザー','ワイパーリフレッシュツール'}
Q('\n■ 使い方ごと（分け方は Claude の判断）')
line('車を洗う・拭く・見えやすくする', [r for r in R2 if r['x'] in WASH]); line('車の中で置く・掛ける・固定・明かり', [r for r in R2 if CAR(r) and r['x'] not in WASH])
for k in ('夏（暑さ・日差し・虫）', '足・腰・体', '家・掃除の道具', '冬（防寒・加湿）', '美容・身だしなみ'): line(k, [r for r in R2 if r['kind'] == k])
Q('\n■ 3つの条件（車まわり・4,400円未満・原価率27%以下）がいくつそろうか')
for n in (3, 2, 1, 0): line(f'{n}つ', [r for r in R2 if CAR(r)+(r['up'] < 4400)+(r['cr'] <= .27) == n])
Q('\n■ 3つともそろう商品'); 
for r in sorted([r for r in R2 if CAR(r) and r['up'] < 4400 and r['cr'] <= .27], key=lambda r: -r['gpc']):
    Q(f"  {'★' if r['nh'] else '　'}{r['x']}｜来た100人 {r['u100']:.1f}個｜残る粗利 {r['gpc']:.0f}円｜最初の14日 {r['rat']:.2f}｜いまの値段なら {r['now']:.2f}")
open('feature_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n')
