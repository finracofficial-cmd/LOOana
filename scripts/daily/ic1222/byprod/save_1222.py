import json, glob, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54'
want={'5e8c0bad63a129a3c62a451b2a16b139917f1fafb9b0cbc950befb33d447964c':'meta_ag_1125_1214_raw.json','9d6e023344d5f9e88e1369b19b94ae46dfc725d3d44e41812bd5a0056d553763':'meta_ag_1215_1222_raw.json','bcd89cdf5c4f2323e03a9304c04b6078c9baf1d4f1b6cf16b722756c8b8a23de':'meta_rank_1118_1124_raw.json','3f6826e0305b90567c335260824ee61ff761ad22178edcbe611b903bcfbdd472':'meta_rank_1216_1222_raw.json'}
dec=json.JSONDecoder()
def walk(o):
    if isinstance(o,str):
        i=o.find('{"success"')
        while i>=0:
            try:
                d,_=dec.raw_decode(o[i:]); s=(d.get('data') or {}).get('schedule_id')
                if s in want: json.dump(d,open(D+want[s],'w',encoding='utf-8'),ensure_ascii=False); got.add(s)
            except Exception: pass
            i=o.find('{"success"',i+10)
    elif isinstance(o,dict): [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
got=set()
for l in open(T+'.jsonl',encoding='utf-8'):
    if any(k in l for k in want):
        try: walk(json.loads(l))
        except Exception: pass
print(len(got),'/',len(want))
d=json.load(open(T+'/tool-results/mcp-Shopify-graphql_query-nxmhrglgvvlg.txt')); o={}
for k,v in d['data'].items():
    assert not v['parseErrors'],v['parseErrors']; o[k]=v['tableData']['rows']; print(k,len(o[k]))
json.dump(o,open(D+'shop_pages_1125_1222_raw.json','w',encoding='utf-8'),ensure_ascii=False)
