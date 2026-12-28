import sys,json; sys.path.insert(0,".")
from apna_circuit import web
r=web.run({"do":"/api/promise","real":True,"live":True,"broker":"","state":None,"q":{"plain":"1","losses":"2"},"text":"this is my family's money"},"why"); r=web.run({"do":"/api/confirm","real":True,"live":True,"broker":"","state":r["state"],"q":{}},"why")
for t in ("Got a sure tip on Telegram. Taking double.",):
    d=web.run({"do":"/api/why","real":True,"live":True,"broker":"","state":r["state"],"q":{"lang":"en"},"text":t},"why")["result"]; print("OUT",json.dumps({k:v for k,v in d.items() if k!="audio"},ensure_ascii=False,default=str))
