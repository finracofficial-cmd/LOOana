# -*- coding: utf-8 -*-
"""12/18 14時台 ユーザー「今まで売れてたのに売れなくなってきた商品が目立つ。広告で出している商品の売れ行き・利益・倍率の推移を日別で直近で」
数字は data/daily だけ（新しい取得なし・12/17 の広告費は 12/18 00時台の暫定）。
利益 = 売上（値引後）− 原価 − 広告費。倍率 = 粗利 ÷ 広告費。原価は product_tabs.py の表（ナノガラス脱毛パッドは 752 で一律）。
1人呼ぶ値段 = 広告費 ÷ リンククリック（daily_ad_video.csv）。来た1人から残る粗利 = 粗利 ÷ リンククリック。"""
import csv, sys, collections, datetime
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
END = datetime.date(2026, 12, 17)
LIVE = ['ナノガラス脱毛パッド', '伸縮ガラスクリーナー', 'スマートノーズEMS美顔器', '4-in-1マルチクリーナー', 'W固定スマホ車載ホルダー',
        'ワイド水切りワイパー', '快適マジックインソール', '高見えレザードアポケット', 'クリアビューレインガードフィルム',
        'ポータブルヒートシーラー', '携帯電動シェーバー']
STOPPED = ['2WAY防眩サンバイザー', '360°マルチクリップ車載スマホホルダー']
LABEL = {'スマートノーズEMS美顔器': 'スマートノーズEMS美顔器 v2', '快適マジックインソール': '快適マジックインソール v3→v4-2',
         '高見えレザードアポケット': '高見えレザードアポケット v2', 'クリアビューレインガードフィルム': 'クリアビューレインガードフィルム v2',
         'ポータブルヒートシーラー': 'ポータブルヒートシーラー v3', '携帯電動シェーバー': '携帯電動シェーバー v3'}
S = {n: {r['date']: r for r in g['series'](n)} for n in LIVE + STOPPED}
# クリック（キャンペーン → 商品）
K = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0]))
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    p = g['_camp'](r['campaign']); a = K[p][r['date']]; a[0] += float(r['cost']); a[1] += int(float(r['link_clicks'] or 0))
# カタログ全部（テスト）: 印つきの注文
CAT = collections.defaultdict(lambda: [0, 0])
for r in csv.DictReader(open(R + 'data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['utm_campaign'] == '6966272711008':
        a = CAT[r['date']]; a[0] += int(r['orders']); a[1] += int(r['gross']) - int(r['disc'])
CATAD = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv', encoding='utf-8')):
    if r['campaign'] == 'カタログ全部（テスト）': CATAD[r['date']] += float(r['cost'])
def days(a, b): return [(a + datetime.timedelta(k)).isoformat() for k in range((b - a).days + 1)]
def agg(n, ds):
    ad = sum(S[n][d]['ad'] or 0 for d in ds if d in S[n]); pr = sum(S[n][d]['profit'] for d in ds if d in S[n])
    q = sum(S[n][d]['qty'] or 0 for d in ds if d in S[n]); gp = pr + ad
    c = sum(K[n][d][0] for d in ds); k = sum(K[n][d][1] for d in ds)
    return dict(ad=ad, pr=pr, q=q, gp=gp, r=(gp / ad if ad else None), cpv=(c / k if k else None), rpv=(gp / k if k else None), k=k, n=len(ds))
W = []; e = END
for _ in range(6): W.append((e - datetime.timedelta(6), e)); e -= datetime.timedelta(7)
W = W[::-1]
out = []; P = out.append
P(f'■ 週ごと（7日ずつ・〜{END}）: 1日あたりの利益（倍率）｜個数/日')
P('商品｜' + '｜'.join(f'{a:%m/%d}〜{b:%m/%d}' for a, b in W))
rows = []
for n in LIVE + STOPPED:
    cells = []; rs = []
    for a, b in W:
        x = agg(n, days(a, b))
        if x['ad'] < 1: cells.append('—'); rs.append(None); continue
        cells.append(f"{x['pr']/7/1000:+.1f}千（{x['r']:.2f}）{x['q']/7:.1f}個"); rs.append(x)
    P(LABEL.get(n, n) + ('（12/18 停止）' if n in STOPPED else '') + '｜' + '｜'.join(cells))
    rows.append((n, rs))
cc = []
for a, b in W:
    ds = days(a, b); ad = sum(CATAD[d] for d in ds); o = sum(CAT[d][0] for d in ds); s = sum(CAT[d][1] for d in ds)
    cc.append(f"{o/7:.1f}件/日（売上÷広告費 {s/ad:.2f}）" if ad else '—')
P('カタログ全部（テスト）※印つきの注文だけ｜' + '｜'.join(cc))
P('')
P('■ 週ごと: 1人呼ぶ値段 → 来た1人から残る粗利（円）')
for n, rs in rows:
    P(LABEL.get(n, n) + '｜' + '｜'.join(f"{x['cpv']:.0f}→{x['rpv']:.0f}" if x and x['cpv'] else '—' for x in rs))
P('')
P(f'■ 日ごと（直近14日）: 個数｜利益｜倍率')
D14 = days(END - datetime.timedelta(13), END)
P('商品｜' + '｜'.join(d[5:] for d in D14))
for n in LIVE + STOPPED:
    cs = []
    for d in D14:
        r = S[n].get(d)
        if not r or (r['ad'] or 0) < 1: cs.append('—'); continue
        cs.append(f"{r['qty'] or 0}個 {r['profit']/1000:+.1f}千 {(r['profit']+r['ad'])/r['ad']:.2f}")
    P(LABEL.get(n, n) + '｜' + '｜'.join(cs))
cs = []
for d in D14:
    cs.append(f"{CAT[d][0]}件 {CAT[d][1]/CATAD[d]:.2f}" if CATAD[d] else '—')
P('カタログ全部（テスト）（印つき注文・売上÷広告費）｜' + '｜'.join(cs))
# 店全体は scripts/chatgpt/export_pack.py の 02_店全体_日別.csv を使う（ここで商品から足すと、売上の無いキャンペーンの広告費が漏れる）
open('trend_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
