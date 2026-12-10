# -*- coding: utf-8 -*-
"""12/11 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）。save_raws は別に作った"""
from shift_day import shift
DAYS = {'1208', '1209', '1210'}
P = [('fix1208ad.py', 'fix1209ad.py'), ('w1209.py', 'w1210.py'), ('append1209.py', 'append1210.py'), ('o1209/prep_1209.py', 'o1210/prep_1210.py'),
     ('o1209/snap_1210.py', 'o1210/snap_1211.py'), ('an1210.py', 'an1211.py'), ('moves1210.py', 'moves1211.py'), ('o1209/day_1209.py', 'o1210/day_1210.py'),
     ('o1209/prod_1210.py', 'o1210/prod_1211.py'), ('o1209/mix_1210.py', 'o1210/mix_1211.py'), ('o1209/deep_1210.py', 'o1210/deep_1211.py'),
     ('o1209/ad_ctr_1210.py', 'o1210/ad_ctr_1211.py'), ('o1209/wow_1210.py', 'o1210/wow_1211.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
