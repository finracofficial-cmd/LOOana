# 12/22 22時台の取得を保存（Shopify は道具が保存したファイル・Meta は会話の記録から）
import json,glob,sys
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54'
def rows(o): return {k:v['tableData']['rows'] for k,v in o['data'].items()}
a=json.loads(open(T+'/tool-results/mcp-Shopify-graphql_query-qmlrlzurikgo.txt',encoding='utf-8').read()); a=rows(a)
b=json.loads(open(T+'/tool-results/toolu_01BMukEmz9EcwM1DiMgKnSX6.txt',encoding='utf-8').read()); a.update(rows(b))
json.dump(a,open('shop_raw.json','w',encoding='utf-8'),ensure_ascii=False)
print({k:len(v) for k,v in a.items()})
S={'111b892d9a6bef4d262c65e4bd3130d81f045873fface30bc52881c18c1ea73a':'meta_camp_day_raw.json','1c7499823db0316e21514d48271367cd4a001488f7c1551dde7a4a35c6507686':'meta_age_day_raw.json'}
def walk(x):
    if isinstance(x,str): yield x
    elif isinstance(x,dict):
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
for l in open(T+'.jsonl',encoding='utf-8'):
    if not any(s in l for s in S): continue
    for t in walk(json.loads(l)):
        i=t.find('{"success"')
        if i<0: continue
        try: d,_=json.JSONDecoder().raw_decode(t[i:])
        except Exception: continue
        sid=(d.get('data') or {}).get('schedule_id') if isinstance(d.get('data'),dict) else None
        if sid in S and isinstance(d['data'].get('data'),str): json.dump(d,open(S[sid],'w',encoding='utf-8'),ensure_ascii=False); print(S[sid],len(d['data']['data']))
