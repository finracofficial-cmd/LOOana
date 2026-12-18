# -*- coding: utf-8 -*-
"""12/18 21時台 ユーザー「ナノガラス脱毛パッド⇒Clarityでみてみて」。Clarity Data Export API（直近1・2・3日・dimension1=Campaign）。
引き算で24時間ずつの窓に分け（A＝12/15 21:47〜12/16 21:47・B＝〜12/17 21:47・C＝〜12/18 21:47）、ナノガラス脱毛パッドのキャンペーンと、ほかの商品の広告を並べる。
生データは scratchpad（集計値だけ・個人の情報なし）。トークンはファイルに書いていない。"""
import json, sys, collections
S = sys.argv[1]
NAME = {'6982162094208': 'ナノガラス脱毛パッド', '52565416390612': '伸縮ガラスクリーナー', '52550574686812': 'W固定スマホ車載ホルダー',
        '6966272711008': 'カタログ全部（テスト）', None: '印なし'}
def load(n):
    d = json.load(open(f'{S}/camp_d{n}.json'))
    out = collections.defaultdict(dict)
    for m in d:
        for r in m['information']:
            c = r.get('Campaign')
            out[c][m['metricName']] = r
    return out
D = {n: load(n) for n in (1, 2, 3)}
def val(d, c, metric, key):
    r = d.get(c, {}).get(metric)
    if not r: return None
    v = r.get(key)
    try: return float(v)
    except: return None
# 窓ごとのセッション数と「その指標があったセッション数」を引き算で出す
def window(c, metric):
    res = []
    for a, b in ((1, 0), (2, 1), (3, 2)):
        sa = val(D[a], c, metric, 'sessionsCount'); pa = val(D[a], c, metric, 'sessionsWithMetricPercentage')
        sb = val(D[b], c, metric, 'sessionsCount') if b else 0; pb = val(D[b], c, metric, 'sessionsWithMetricPercentage') if b else 0
        if sa is None: res.append(None); continue
        na = sa * (pa or 0) / 100; nb = (sb or 0) * (pb or 0) / 100
        res.append(((sa - (sb or 0)), na - nb))
    return res
metrics = list(D[3][next(iter(D[3]))].keys())
print('指標:', metrics)
# Traffic・ScrollDepth・EngagementTime の中身の形を見る
for m in metrics:
    for c in ('6982162094208',):
        print(m, json.dumps(D[3].get(c, {}).get(m), ensure_ascii=False)[:300])

NAME.update({'52592748435012': '高見えレザードアポケット v2', '52592440552412': '快適マジックインソール v4-2', '52588964154012': '2WAY防眩サンバイザー',
             '52587769765412': 'クリアビューレインガードフィルム v2', '52585951025212': '360°マルチクリップ車載スマホホルダー',
             '52585638480412': 'スマートノーズEMS美顔器 v2', '52583270619412': 'ワイド水切りワイパー', '52564932932612': '4-in-1マルチクリーナー',
             '52593388009812': 'ポータブルヒートシーラー v3', '52593431593812': '携帯電動シェーバー v3'})
def ses(d, c):
    r = d.get(c, {}).get('Traffic'); return float(r['totalSessionCount']) if r else 0.0
def avg(d, c, metric, key):
    r = d.get(c, {}).get(metric); return float(r[key]) if r and r.get(key) is not None else None
def win_avg(c, metric, key):
    # 窓の平均＝（n日の平均×n日のセッション − (n−1)日の平均×(n−1)日のセッション）÷ 窓のセッション（目安）
    res = []
    for a, b in ((1, 0), (2, 1), (3, 2)):
        sa, va = ses(D[a], c), avg(D[a], c, metric, key)
        sb, vb = (ses(D[b], c), avg(D[b], c, metric, key)) if b else (0.0, 0.0)
        if va is None or sa - sb < 30: res.append(None); continue
        res.append((va * sa - (vb or 0) * sb) / (sa - sb))
    return res
def win_pct(c, metric):
    res = []
    for a, b in ((1, 0), (2, 1), (3, 2)):
        ra = D[a].get(c, {}).get(metric); rb = D[b].get(c, {}).get(metric) if b else None
        if not ra: res.append(None); continue
        sa = float(ra['sessionsCount']); na = sa * float(ra['sessionsWithMetricPercentage']) / 100
        sb = float(rb['sessionsCount']) if rb else 0.0; nb = sb * float(rb['sessionsWithMetricPercentage']) / 100 if rb else 0.0
        res.append((na - nb) / (sa - sb) * 100 if sa - sb >= 30 else None)
    return res
def f(x, fmt): return '—' if x is None else format(x, fmt)
out = ['# Clarity（Data Export API・直近72時間を24時間ずつ）広告のキャンペーンごと。C＝直近24時間（12/17 21:47〜12/18 21:47）・B＝その前・A＝さらに前（12/15 21:47〜）',
       '# スクロールと操作時間は「n日の平均×セッション」の引き算で出した目安。％は「その出来事があったセッションの割合」',
       '# 列: セッション｜スクロールの深さ平均｜操作していた時間（秒）｜ページにいた時間（秒）｜反応しないクリック｜すぐ戻る｜エラーが出たクリック｜イライラクリック｜スクリプトのエラー']
order = sorted(D[3].keys(), key=lambda c: -ses(D[3], c))
for c in order:
    if ses(D[3], c) < 150: continue
    out.append(f"\n■ {NAME.get(c, c)}（3日 {ses(D[3], c):,.0f}セッション）")
    S3 = [ses(D[1], c), ses(D[2], c) - ses(D[1], c), ses(D[3], c) - ses(D[2], c)]
    sd = win_avg(c, 'ScrollDepth', 'averageScrollDepth'); at = win_avg(c, 'EngagementTime', 'activeTime'); tt = win_avg(c, 'EngagementTime', 'totalTime')
    dc, qb, ec, rc, se = (win_pct(c, m) for m in ('DeadClickCount', 'QuickbackClick', 'ErrorClickCount', 'RageClickCount', 'ScriptErrorCount'))
    for i, lab in ((2, 'A 12/15夜〜16夜'), (1, 'B 12/16夜〜17夜'), (0, 'C 12/17夜〜18夜')):
        out.append(f"  {lab}: {S3[i]:,.0f}｜{f(sd[i], '.1f')}%｜{f(at[i], '.0f')}秒｜{f(tt[i], '.0f')}秒｜{f(dc[i], '.1f')}%｜{f(qb[i], '.1f')}%｜{f(ec[i], '.1f')}%｜{f(rc[i], '.1f')}%｜{f(se[i], '.0f')}%")
open('scripts/daily/ic1218/clarity/clarity_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))

# 「前」: 12/12 19:40 に取った Browser×Campaign（12/09夜〜12/12夜の72時間）を、ブラウザをまとめてキャンペーンごとに足す
P = 'scripts/daily/ic1212/clarity/clarity_browser_campaign_d3_raw.json'
d = json.load(open(P))
agg = collections.defaultdict(lambda: collections.defaultdict(float))
for m in d:
    for r in m['information']:
        c = r.get('Campaign')
        if m['metricName'] == 'Traffic': agg[c]['s'] += float(r['totalSessionCount'])
for m in d:
    for r in m['information']:
        c = r.get('Campaign'); s = None
        # ブラウザ行のセッション数を Traffic から引く
        if m['metricName'] in ('ScrollDepth', 'EngagementTime'):
            key = (c, r.get('Browser'))
            agg[c]['_rows'] += 0
for m in d:
    if m['metricName'] != 'Traffic': continue
    for r in m['information']:
        agg[(r.get('Campaign'), r.get('Browser'))]['s'] = float(r['totalSessionCount'])
for m in d:
    if m['metricName'] not in ('ScrollDepth', 'EngagementTime'): continue
    for r in m['information']:
        k = (r.get('Campaign'), r.get('Browser')); s = agg[k]['s']
        c = r.get('Campaign')
        if m['metricName'] == 'ScrollDepth' and r.get('averageScrollDepth') is not None:
            agg[c]['sd'] += float(r['averageScrollDepth']) * s; agg[c]['sd_s'] += s
        if m['metricName'] == 'EngagementTime' and r.get('activeTime') is not None:
            agg[c]['at'] += float(r['activeTime']) * s; agg[c]['tt'] += float(r['totalTime']) * s; agg[c]['et_s'] += s
out2 = ['\n# 前の72時間（12/09夜〜12/12夜・12/12 19:40 に取ったもの）との比べ（スクロール｜操作していた時間｜ページにいた時間）']
for c in ('6982162094208', '52585638480412', '52565416390612', '52550574686812', '52564932932612', '6966272711008'):
    a = agg[c]
    if not a.get('sd_s'): continue
    now = (avg(D[3], c, 'ScrollDepth', 'averageScrollDepth'), avg(D[3], c, 'EngagementTime', 'activeTime'), avg(D[3], c, 'EngagementTime', 'totalTime'))
    out2.append(f"  {NAME.get(c, c)}: 前 {a['s']:,.0f}セッション {a['sd']/a['sd_s']:.1f}%｜{a['at']/a['et_s']:.0f}秒｜{a['tt']/a['et_s']:.0f}秒 → "
                f"今 {ses(D[3], c):,.0f}セッション {now[0]:.1f}%｜{now[1]:.0f}秒｜{now[2]:.0f}秒")
open('scripts/daily/ic1218/clarity/clarity_1218.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n')
print('\n'.join(out2))
