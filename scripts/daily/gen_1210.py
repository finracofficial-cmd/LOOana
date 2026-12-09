# -*- coding: utf-8 -*-
"""12/10 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）。save_raws は別に作った"""
from shift_day import shift
DAYS = {'1207', '1208', '1209'}
P = [('fix1207ad.py', 'fix1208ad.py'), ('w1208.py', 'w1209.py'), ('append1208.py', 'append1209.py'), ('o1208/prep_1208.py', 'o1209/prep_1209.py'),
     ('o1208/snap_1209.py', 'o1209/snap_1210.py'), ('an1209.py', 'an1210.py'), ('moves1209.py', 'moves1210.py'), ('o1208/day_1208.py', 'o1209/day_1209.py'),
     ('o1208/prod_1209.py', 'o1209/prod_1210.py'), ('o1208/mix_1209.py', 'o1209/mix_1210.py'), ('o1208/deep_1209.py', 'o1209/deep_1210.py'),
     ('o1208/ad_ctr_1209.py', 'o1209/ad_ctr_1210.py'), ('o1208/wow_1209.py', 'o1209/wow_1210.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
