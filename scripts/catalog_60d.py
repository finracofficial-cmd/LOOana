"""カタログの商品を「前の30日」と「直近30日」で並べて、外す・残すを決める（2026-12-25）。
使い方: python3 scripts/catalog_60d.py <前の30日の catalog_money の結果.txt> <直近30日の結果.txt> [保存先]
線（1か月だけでは外さない）:
  外す   … 自分の広告が無い商品で、直近30日 3,000円以上・0個 で60日も 1.0 未満 → Shopify の「公開」で Facebook & Instagram をオフ
  セット … 自分の広告がある商品で、60日 1万円以上・両方の月とも 1.0 未満 → Meta の商品セットの条件から外す（Shopify の公開は触らない）
"""
import re, sys, math
OWN = {'ソーラー充電式トランクセンサーライト','4-in-1マルチクリーナー','スマートノーズEMS美顔器','ナノガラス脱毛パッド','伸縮ガラスクリーナー',
       'W固定スマホ車載ホルダー','油膜除去＆撥水ガラスクリーナー','高見えレザードアポケット','ワイド水切りワイパー','クリアビューレインガードフィルム',
       '快適マジックインソール','クリップ式ソーラーセンサーライト'}   # 自分の広告が出ている商品（止めたら消す・出したら足す）
def rd(f):
    d = {}
    for l in open(f, encoding='utf-8'):
        m = re.match(r'^(▼|　)(.+?)｜広告費 ([\d,]+)（.*?）｜売れた (\d+)個｜倍率 (\S+?)｜([+-]?[\d,]+)円', l)
        if m: d[m[2]] = (int(m[3].replace(',', '')), int(m[4]), int(m[6].replace(',', '')))
    assert d, f
    return d
a, b = rd(sys.argv[1]), rd(sys.argv[2])
r = lambda s, p: (s + p) / s if s else None
f = lambda x: f'{x:.2f}' if x is not None else '-'
out = ['商品｜前の30日 広告費・個数・倍率｜直近30日｜60日 広告費・個数・倍率・利益｜判定']
for n in sorted(set(a) | set(b), key=lambda n: -(a.get(n, (0,0,0))[0] + b.get(n, (0,0,0))[0])):
    x, y = a.get(n, (0,0,0)), b.get(n, (0,0,0)); s, u, p = (x[i] + y[i] for i in range(3))
    if s < 3000: continue
    v = ''
    if n in OWN:
        if s >= 10000 and x[0] and y[0] and r(x[0], x[2]) < 1 and r(y[0], y[2]) < 1: v = '★セットから外す'
    elif y[0] >= 3000 and y[1] == 0 and r(s, p) < 1: v = '★外す'
    out.append(f'{n}｜{x[0]:,}円 {x[1]}個 {f(r(x[0],x[2]))}｜{y[0]:,}円 {y[1]}個 {f(r(y[0],y[2]))}｜{s:,}円 {u}個 {f(r(s,p))} {p:+,}円｜{v}')
if len(sys.argv) > 3: open(sys.argv[3], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
