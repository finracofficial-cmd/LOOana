# -*- coding: utf-8 -*-
"""12/09 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）。prep・append・save_raws は別に作った"""
from shift_day import shift
DAYS = {'1206', '1207', '1208'}
P = [('fix1206ad.py', 'fix1207ad.py'), ('w1207.py', 'w1208.py'),
     ('o1207/snap_1208.py', 'o1208/snap_1209.py'), ('an1208.py', 'an1209.py'), ('moves1208.py', 'moves1209.py'), ('o1207/day_1207.py', 'o1208/day_1208.py'),
     ('o1207/prod_1208.py', 'o1208/prod_1209.py'), ('o1207/mix_1208.py', 'o1208/mix_1209.py'), ('o1207/deep_1208.py', 'o1208/deep_1209.py'),
     ('o1207/ad_ctr_1208.py', 'o1208/ad_ctr_1209.py'), ('o1207/wow_1208.py', 'o1208/wow_1209.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
