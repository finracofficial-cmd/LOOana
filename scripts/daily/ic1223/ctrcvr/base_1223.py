# -*- coding: utf-8 -*-
"""12/23 15時台 ユーザー「ctrがたかい、cvrがたかい、それに特徴するものを分析すれば良さそうか？」
winners_1213.py の部品（商品ごとの最初の配信日・粗利・Meta の数字）を 12/22 まで進めて読むだけ。"""
import io, contextlib, os
R = '/home/user/LOOana/'; os.chdir(R)
src = open(R + 'scripts/daily/ic1213/winners/winners_1213.py', encoding='utf-8').read()
src = src.replace("os.path.dirname(os.path.abspath(__file__)) + '/'", repr(R + 'scripts/daily/ic1213/winners/'))
src = src.replace("os.chdir(D0 + '../../../..')", "os.chdir(%r)" % R)
src = src.replace("scripts/daily/w1212.py", "scripts/daily/w1222.py").replace("ALLD[-1] == '2026-12-12'", "ALLD[-1] == '2026-12-22'")
src = src[:src.index("open(D0 + 'winners_1213.txt'")]
src = src.replace("miss = sorted(x for x in PROD if x not in KIND); assert not miss, miss", "KIND.update(EXTRA); miss = sorted(x for x in PROD if x not in KIND); assert not miss, miss")
EXTRA = {'油膜除去＆撥水ガラスクリーナー': '車まわり', 'ソーラー充電式トランクセンサーライト': '車まわり', '伸縮式2WAY洗車モップ': '車まわり',
         '車用ヒートシートクッション': '車まわり', '高級車用ヘッドレスト＆腰用サポート': '車まわり', '電動スピンスクラバー': '家・掃除の道具',
         'ホットビューラー': '美容・身だしなみ', '静電気ペット毛取りグローブ': 'その他'}
W = {'EXTRA': EXTRA, '__name__': 'w'}
with contextlib.redirect_stdout(io.StringIO()): exec(src, W)
