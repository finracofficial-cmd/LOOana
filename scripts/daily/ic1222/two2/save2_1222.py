import json
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54'
a={}
for f in ('toolu_01BHYNE6CLbbKup9yhBB4b9r.txt','mcp-Shopify-graphql_query-jlzxzmrtqasg.txt'):
    o=json.loads(open(T+'/tool-results/'+f,encoding='utf-8').read()); a.update({k:v['tableData']['rows'] for k,v in o['data'].items()})
json.dump(a,open('shop_os_raw.json','w',encoding='utf-8'),ensure_ascii=False); print({k:len(v) for k,v in a.items()})
S='02b343bff36dfb9063056c1f809a6d8481a537205e7fdc446dac7881739c4ae1'
def walk(x):
    if isinstance(x,str): yield x
    elif isinstance(x,dict):
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
for l in open(T+'.jsonl',encoding='utf-8'):
    if S not in l: continue
    for t in walk(json.loads(l)):
        i=t.find('{"success"')
        if i<0: continue
        try: d,_=json.JSONDecoder().raw_decode(t[i:])
        except Exception: continue
        if isinstance(d.get('data'),dict) and d['data'].get('schedule_id')==S and isinstance(d['data'].get('data'),str):
            json.dump(d,open('meta_device_day_raw.json','w',encoding='utf-8'),ensure_ascii=False); print(len(d['data']['data']))
