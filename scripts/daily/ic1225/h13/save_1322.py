# -*- coding: utf-8 -*-
"""12/25 13:2x に取った4本を会話の記録から保存（checkouts の行は落とす）"""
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
        if o.startswith('{"data"'):
            k=set(d['data']) if isinstance(d['data'],dict) else set()
            if {'h','so','p','u','od'}<=k: got['shop_1322']=d
            if {'p14','t14','p30','t30','td','s30'}<=k: got['catalog_lp_1322']=d
        else:
            for a,b in (('cf6ddbf582e5','meta_ad_1322'),('cecba5d0418b','catalog_cost_30d')):
                if a in o[:900]: got[b]=d
for l in open(src,encoding='utf-8',errors='replace'):
    if '"p14' in l or 'p14' in l or '\\"so\\"' in l or 'cf6ddbf582e5' in l or 'cecba5d0418b' in l:
        try: walk(json.loads(l))
        except Exception: pass
for k,d in got.items():
    if k.startswith(('shop','catalog_lp')):
        for v in d['data'].values():
            t=(v or {}).get('tableData') if isinstance(v,dict) else None
            if t: t['rows']=[r for r in t['rows'] if '/checkouts/' not in json.dumps(r)]
    json.dump(d,open(k+'_raw.json','w'),ensure_ascii=False); print(k,len(json.dumps(d)),list(d.get('data',{}))[:8])
