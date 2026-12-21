# 12/21 19時台 ユーザー「この記事の考え方参考になるかも」（note: 【Meta広告】CPM激動の中で成果を安定させる運用の考え方・2024/8/13）
# 記事の主張のうち LOOTY の保存データで確かめられるものを並べる
#  ① Meta の広告ごとの3つのランキング（品質・エンゲージメント率・コンバージョン率）と見せる値段（7日 12/14〜12/20）
#  ② 同じ商品の2本の広告で、品質ランキングの低い方の見せる値段は高いか
#  ③ 広告セットごとの Meta の購入（7日）＝週50件に届く広告セットはいくつか（data/daily/daily_ad_video.csv）
import json, csv, collections
out = []
raw = json.load(open('ad_ranking_1214_1220_raw.json'))['data']['data'].splitlines()[1:]
J = {'Above average': '平均以上', 'Average': '平均', 'Below average (bottom 35%)': '平均以下（下位35%）',
     'Below average (bottom 20%)': '平均以下（下位20%）', 'Below average (bottom 10%)': '平均以下（下位10%）', 'No rating': '評価なし'}
R = []
for l in raw:
    p = next(csv.reader([l.strip()]))
    c, s, a, aid, q, e, v, cost, imp, clk = p
    R.append(dict(c=c, s=s, a=a, aid=aid, q=q, e=e, v=v, cost=float(cost), imp=int(imp), clk=int(clk)))
assert len(R) == 31
out.append('① 広告ごとの Meta のランキング（12/14〜12/20・広告費3,000円超）')
out.append('キャンペーン / 広告セット / 広告｜品質｜エンゲージメント率｜コンバージョン率｜広告費｜1,000回の値段｜クリック率')
for r in sorted(R, key=lambda x: -x['cost']):
    out.append(f"{r['c']} / {r['s']} / {r['a']}｜{J[r['q']]}｜{J[r['e']]}｜{J[r['v']]}｜{r['cost']:,.0f}｜{r['cost']/r['imp']*1000:,.0f}円｜{r['clk']/r['imp']:.2%}")
cnt = collections.Counter(J[r['q']] for r in R)
out.append('品質の内訳: ' + '・'.join(f'{k} {v}本' for k, v in cnt.most_common()))
rated = [r for r in R if r['e'] != 'No rating']
out.append(f"エンゲージメント率 平均以上 {sum(r['e']=='Above average' for r in rated)}/{len(rated)}本・コンバージョン率 平均以上 {sum(r['v']=='Above average' for r in rated)}/{len(rated)}本（評価のある広告）")
out.append('')
out.append('② 同じ商品の2本で、品質の低い方の1,000回の値段（届いた相手の顔ぶれはそろえていない）')
pairs = [(('ナノガラス脱毛パッド','ナノガラス脱毛パッド２','A'), ('ナノガラス脱毛パッド','ナノガラス脱毛パッド２冬テスト','A')),
         (('ワイド水切りワイパー','ワイド水切りワイパー','A'), ('ワイド水切りワイパー','ワイド水切りワイパー','B')),
         (('伸縮ガラスクリーナー','伸縮ガラスクリーナー','A'), ('伸縮ガラスクリーナー','伸縮ガラスクリーナー','C')),
         (('スマートノーズEMS美顔器v2','スマートノーズEMS美顔器v2','B'), ('スマートノーズEMS美顔器v2','スマートノーズEMS美顔器v2','A')),
         (('クリアビューレインガードフィルムv2','クリアビューレインガードフィルムv2','B'), ('クリアビューレインガードフィルムv2','クリアビューレインガードフィルムv2','C'))]
idx = {(r['c'], r['s'], r['a']): r for r in R}
hi = 0
for g, b in pairs:
    G, B = idx[g], idx[b]
    cg, cb = G['cost']/G['imp']*1000, B['cost']/B['imp']*1000
    hi += cb > cg
    out.append(f"{g[1]} {g[2]}（品質 {J[G['q']]}）{cg:,.0f}円 ↔ {b[1]} {b[2]}（{J[B['q']]}）{cb:,.0f}円 ＝ ×{cb/cg:.2f}（表示 {G['imp']:,}・{B['imp']:,}回）")
out.append(f'品質の低い方が高かった組: {hi}/{len(pairs)}')
out.append('')
out.append('③ 広告セットごとの Meta の購入（12/14〜12/20・data/daily/daily_ad_video.csv）')
S = collections.defaultdict(lambda: [0.0, 0]); D = collections.defaultdict(set)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    if '2026-12-14' <= r['date'] <= '2026-12-20':
        k = (r['campaign'], r['adset']); S[k][0] += float(r['cost'] or 0); S[k][1] += int(float(r['purchases'] or 0))
        if float(r['cost'] or 0) > 0: D[k].add(r['date'])
full = [(k, v) for k, v in S.items() if len(D[k]) == 7 and v[0] > 3000]
for k, v in sorted(full, key=lambda x: -x[1][1]):
    out.append(f"{k[0]} / {k[1]}｜購入 {v[1]}件/週｜広告費 {v[0]:,.0f}")
out.append(f"7日とも配信した広告セット {len(full)}本のうち週50件以上: {sum(v[1] >= 50 for k, v in full)}本")
tot = sum(v[1] for v in S.values()); out.append(f'アカウントの購入（Meta 計上）{tot}件/週')
pr = collections.defaultdict(int)
for k, v in S.items(): pr[k[0]] += v[1]
out.append('商品でまとめると: ' + '・'.join(f'{c} {n}件' for c, n in sorted(pr.items(), key=lambda x: -x[1])[:5]))
open('note_check_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
