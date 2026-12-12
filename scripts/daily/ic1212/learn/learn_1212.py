# -*- coding: utf-8 -*-
"""12/12 10:4x ユーザー「metaがこの2日の悪いパフォーマンスを見て買ってくれそうな人に学習したってことは？」
確かめられること: ①今日届いた相手（年代×性別・配置）は前の日と違うか ②過去に「悪い日が2日続いたあと」の次の日はふだんより良かったか
入力: meta_age_gender_1128_1212_raw.json・meta_placement_1128_1212_raw.json（10:4x 取得・12/12 は途中）・data/daily/daily_sales.csv・daily_ad.csv・daily_order_bands.csv。数字はここに書かない。"""
import json, collections, csv, statistics as st, math, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = []
def P(s=''): print(s); out.append(s)
f = lambda s: 0.0 if s in ('null', '') else float(s)
# ---- ① 届いた相手 ----
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0] * 5))
for l in json.load(open('meta_age_gender_1128_1212_raw.json'))['data'].splitlines()[1:]:
    q = l.strip().split(',')
    if q[1] == 'Unknown' or q[2] == 'unknown': continue
    x = A[q[0]][(q[1], q[2])]
    for i in range(5): x[i] += f(q[3 + i])
def mix(days):
    c = collections.defaultdict(lambda: [0.0] * 5)
    for d in days:
        for k, v in A[d].items():
            for i in range(5): c[k][i] += v[i]
    return c
WIN = [('12/02〜12/08', [f'2026-12-{d:02d}' for d in range(2, 9)]), ('12/09〜12/11（悪かった3日）', ['2026-12-09', '2026-12-10', '2026-12-11']), ('12/12（今日・途中）', ['2026-12-12'])]
P('■ ① 届いた相手（広告費の割合）')
grp = {'女性 18〜44': lambda k: k[1] == 'female' and k[0] in ('18-24', '25-34', '35-44'), '女性 45以上': lambda k: k[1] == 'female' and k[0] in ('45-54', '55-64', '65+'),
       '男性 18〜44': lambda k: k[1] == 'male' and k[0] in ('18-24', '25-34', '35-44'), '男性 45以上': lambda k: k[1] == 'male' and k[0] in ('45-54', '55-64', '65+')}
M = {lab: mix(ds) for lab, ds in WIN}
for lab, _ in WIN:
    c = M[lab]; tot = sum(v[0] for v in c.values())
    P(f'  {lab}: ' + '・'.join(f"{g} {sum(v[0] for k, v in c.items() if fn(k))/tot:.0%}" for g, fn in grp.items()) + f"｜1人呼ぶ値段 {tot/sum(v[2] for v in c.values()):.0f}円・クリック率 {sum(v[2] for v in c.values())/sum(v[1] for v in c.values()):.2%}・Meta のカート÷クリック {sum(v[3] for v in c.values())/sum(v[2] for v in c.values()):.1%}・Meta の購入÷クリック {sum(v[4] for v in c.values())/sum(v[2] for v in c.values()):.2%}")
# 今日の顔ぶれを「悪かった3日」の区分ごとの割合で置きかえたら、カート÷クリックはいくつになるか（顔ぶれの分と、同じ区分の中の分に分ける）
t = M['12/12（今日・途中）']; b = M['12/09〜12/11（悪かった3日）']; g = M['12/02〜12/08']
for name, base in (('悪かった3日', b), ('12/02〜12/08', g)):
    tc = sum(v[2] for v in t.values())
    e_atc = sum(t[k][2] * base[k][3] / base[k][2] for k in t if base[k][2]); e_pur = sum(t[k][2] * base[k][4] / base[k][2] for k in t if base[k][2])
    r0 = sum(v[3] for v in base.values()) / sum(v[2] for v in base.values()); p0 = sum(v[4] for v in base.values()) / sum(v[2] for v in base.values())
    P(f"  今日のクリックの顔ぶれに「{name}」の区分ごとの割合を当てると: カート÷クリック {e_atc/tc:.1%}（{name}の実際 {r0:.1%}＝顔ぶれの分 ×{e_atc/tc/r0:.2f}）・購入÷クリック {e_pur/tc:.2%}（×{e_pur/tc/p0:.2f}）｜今日の実際 カート {sum(v[3] for v in t.values())/tc:.1%}・購入 {sum(v[4] for v in t.values())/tc:.2%}")
# 日ごとの 45歳以上の割合（15日）
P('  45歳以上の広告費の割合（日ごと）: ' + '・'.join(f"{d[5:]} {sum(v[0] for k, v in A[d].items() if k[0] in ('45-54','55-64','65+'))/sum(v[0] for v in A[d].values()):.0%}" for d in sorted(A)))
PL = collections.defaultdict(lambda: collections.Counter())
for l in json.load(open('meta_placement_1128_1212_raw.json'))['data'].splitlines()[1:]:
    q = l.strip().split(','); PL[q[0]][q[1] + '/' + q[2]] += f(q[3])
main = ['instagram/feed', 'instagram/instagram_reels', 'instagram/instagram_stories', 'facebook/feed', 'facebook/facebook_reels', 'threads/threads_feed']
P('■ 配置（広告費の割合）')
for lab, ds in WIN:
    c = collections.Counter()
    for d in ds: c.update(PL[d])
    tot = sum(c.values()); P(f'  {lab}: ' + '・'.join(f"{m.split('/')[1].replace('instagram_','IG ').replace('facebook_','FB ')}〔{m.split('/')[0][:2]}〕 {c[m]/tot:.0%}" for m in main))
# ---- ② 過去: 悪い日が2日続いたあとの次の日 ----
S = collections.Counter(); C = collections.Counter()
for r in csv.DictReader(open('../../../../data/daily/daily_sales.csv', encoding='utf-8')): S[r['date']] += float(r['gross']) - abs(float(r['disc']))
for r in csv.DictReader(open('../../../../data/daily/daily_ad.csv', encoding='utf-8')): C[r['date']] += float(r['cost'])
days = sorted(d for d in S if C[d] > 0); R = {d: S[d] / C[d] for d in days}
P('')
P(f'■ ② 過去（{days[0]}〜{days[-1]}・{len(days)}日）: 売上÷広告費が「その前の14日の中央値」より低い日が2日続いたあと、次の日はどうだったか')
rel = {}
for i, d in enumerate(days):
    if i >= 14: rel[d] = R[d] / st.median(R[x] for x in days[i - 14:i])
ks = sorted(rel)
for th, lab in ((0.90, '2日とも 1割以上低い'), (0.85, '2日とも 15%以上低い')):
    nxt = [rel[ks[i + 2]] for i in range(len(ks) - 2) if rel[ks[i]] < th and rel[ks[i + 1]] < th]
    allv = [rel[k] for k in ks]
    P(f"  {lab}: {len(nxt)}回 → 次の日（前14日の中央値を1として）中央値 {st.median(nxt):.2f}・1 を超えた回 {sum(1 for v in nxt if v > 1)}/{len(nxt)}・1.1 を超えた回 {sum(1 for v in nxt if v > 1.1)}/{len(nxt)}｜全部の日は 中央値 {st.median(allv):.2f}・1 を超えた日 {sum(1 for v in allv if v > 1)/len(allv):.0%}・1.1 を超えた日 {sum(1 for v in allv if v > 1.1)/len(allv):.0%}")
x = [rel[ks[i]] for i in range(len(ks) - 1)]; y = [rel[ks[i + 1]] for i in range(len(ks) - 1)]
mx, my = st.mean(x), st.mean(y); cor = sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) * st.pstdev(x) * st.pstdev(y))
P(f'  前の日と次の日の相関 {cor:+.2f}（{len(x)}組。マイナスなら「悪い日の次は良い」・プラスなら「悪い日は続く」）')
P('  直近: ' + '・'.join(f"{d[5:]} {R[d]:.2f}（×{rel[d]:.2f}）" for d in ks[-6:]))
open('learn_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
