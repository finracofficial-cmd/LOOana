# -*- coding: utf-8 -*-
"""12/11 広告費を確定値で上書き（12/13 00時台に data_query(fresh・1日ずつ) で再取得した scripts/daily/o1212/meta_camp_1211_1212_raw.txt の 12/11 の行）。数字は取得ファイルから読む"""
import csv
D='2026-12-11'
FINAL={}
for l in open('scripts/daily/o1212/meta_camp_1211_1212_raw.txt'):
    if l.startswith(D+','):
        p=l.strip().split(',')
        if int(p[2]): FINAL[p[1]]=int(p[2])
TOT=sum(FINAL.values())
rows=list(csv.reader(open('data/daily/daily_ad.csv')))
old=sum(int(r[2]) for r in rows if r and r[0]==D)
n=0
for r in rows:
    if r and r[0]==D:
        assert r[1] in FINAL, ('CSVにあって確定値にないキャンペーン', r)
        if int(r[2])!=FINAL[r[1]]: r[2]=str(FINAL[r[1]]); n+=1
keys=[r[1] for r in rows if r and r[0]==D]; assert sorted(keys)==sorted(FINAL), (sorted(keys), sorted(FINAL))
csv.writer(open('data/daily/daily_ad.csv','w',newline='')).writerows(rows)
tot=sum(int(r[2]) for r in rows if r and r[0]==D); assert tot==TOT, tot
print(D,'暫定',old,'→ 確定',tot,'updated rows',n)
