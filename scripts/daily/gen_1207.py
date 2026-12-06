# -*- coding: utf-8 -*-
"""12/07 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）"""
from shift_day import shift
DAYS = {'1204', '1205', '1206'}
P = [('o1205/prep_1205.py', 'o1206/prep_1206.py'), ('fix1204ad.py', 'fix1205ad.py'), ('append1205.py', 'append1206.py'), ('w1205.py', 'w1206.py'),
     ('o1205/snap_1206.py', 'o1206/snap_1207.py'), ('an1206.py', 'an1207.py'), ('moves1206.py', 'moves1207.py'), ('o1205/day_1205.py', 'o1206/day_1206.py'),
     ('o1205/prod_1206.py', 'o1206/prod_1207.py'), ('o1205/mix_1206.py', 'o1206/mix_1207.py'), ('o1205/deep_1206.py', 'o1206/deep_1207.py'),
     ('o1205/ad_ctr_1206.py', 'o1206/ad_ctr_1207.py'), ('o1205/wow_1206.py', 'o1206/wow_1207.py'), ('o1205/save_raws_1205.py', 'o1206/save_raws_1206.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
