#!/usr/bin/env python3
"""Mescla os relatórios relidos do grupo 'Closeres' no data.js do painel.
Uso: python3 atualizar.py novos.json
novos.json = {"data_referencia":"AAAA-MM-DD","atualizado_em":"ISO","registros":[...]}  (registros no mesmo formato do data.js)
Cada (data, closer) de novos.json substitui o registro existente; o resto do histórico é mantido."""
import json,sys,re,datetime
base=open("data.js",encoding="utf-8").read()
D=json.loads(re.search(r"window\.PAINEL_DATA = (\{.*\});",base,re.S).group(1))
N=json.load(open(sys.argv[1],encoding="utf-8"))
idx={(r["data"],r["closer"]):r for r in D["registros"]}
for r in N["registros"]:
    r.setdefault("avP",0);r.setdefault("avV",0);r.setdefault("vendas",[]);r.setdefault("trat",0);r.setdefault("vet",0);r.setdefault("ind",0);r.setdefault("status","ok");r.setdefault("obs","")
    idx[(r["data"],r["closer"])]=r
R=sorted(idx.values(),key=lambda r:(r["data"],r["closer"]))
nomes={c["nome"] for c in D["closers"]}
erros=[]
for r in R:
    if r["closer"] not in nomes: erros.append(f"closer desconhecido {r['closer']}")
    if r["status"] not in("ok","pendente","folga"): erros.append(f"status inválido {r}")
    if datetime.date.fromisoformat(r["data"]).weekday()==6: erros.append(f"domingo {r['data']} {r['closer']}")
    for v in r["vendas"]:
        if not(3000<=v["valor"]<=60000): erros.append(f"valor suspeito {r['data']} {r['closer']} {v['valor']}")
        if v.get("canal") not in("P","V"): erros.append(f"canal inválido {r['data']} {r['closer']}")
    if r["status"]!="ok" and (r["vendas"] or r["avP"] or r["avV"]): erros.append(f"registro {r['status']} com dados {r['data']} {r['closer']}")
datas=sorted({r["data"] for r in R})
for d in datas:
    cs={r["closer"] for r in R if r["data"]==d}
    if cs!=nomes: erros.append(f"{d}: faltam registros de {sorted(nomes-cs)} (use status pendente/folga)")
if N["data_referencia"] not in datas: erros.append("data_referencia sem registros")
if erros:
    print("ERROS — nada foi gravado:"); [print(" -",e) for e in erros]; sys.exit(1)
D["registros"]=R; D["data_referencia"]=N["data_referencia"]; D["atualizado_em"]=N["atualizado_em"]
open("data.js","w",encoding="utf-8").write("window.PAINEL_DATA = "+json.dumps(D,ensure_ascii=False,indent=1)+";\n")
v=[x for r in R for x in r["vendas"]]
print(f"OK: {len(R)} registros, {len(v)} vendas, R$ {sum(x['valor'] for x in v):,.0f}, D-1 = {D['data_referencia']}")
for d in datas[-14:]:
    rr=[r for r in R if r["data"]==d]; vv=[x for r in rr for x in r["vendas"]]
    print(f"  {d}: {len(vv)} vendas R$ {sum(x['valor'] for x in vv):,.0f} | pendentes: {[r['closer'] for r in rr if r['status']=='pendente']}")
