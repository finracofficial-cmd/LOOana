# -*- coding: utf-8 -*-
"""12/25 13:57 の取得2本を会話の記録から保存"""
import json,glob,os
src=sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'),key=os.path.getmtime)[-1]
got={}
def walk(o):
    if isinstance(o,dict):
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
    elif isinstance(o,str) and o[:8] in ('{"data":','{"succes'):
        try: d=json.loads(o)
        except Exception: return
        if o[:7]=='{"data"' and isinstance(d['data'],dict) and {'pz','tz','cz'}<=set(d['data']): got['shop_1357']=d
        elif 'c9a66c7a9151' in o[:300]: got['meta_ad_1357']=d
for l in open(src,encoding='utf-8',errors='replace'):
    if 'c9a66c7a9151' in l or 'pz' in l:
        try: walk(json.loads(l))
        except Exception: pass
for k,d in got.items(): json.dump(d,open(k+'_raw.json','w'),ensure_ascii=False); print(k)
