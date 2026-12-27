"""Marked reasons before a trade, on real Prism. This second set was written before its first run: 18 of 20 exactly right, 19 of 20 on the exit, no false sign."""
import sys,json; sys.path.insert(0,".")
from concurrent.futures import ThreadPoolExecutor
from apna_circuit import before,sarvam,web
L=[("group mein sab le rahe hain, main bhi le leta hoon","tip",0),("बाबा जी के चैनल पर कॉल आया है BANKNIFTY का","tip",0),("My cousin works at a broker, he told me to buy this","tip",0),("abhi tak 3000 minus hoon, bas barabar kar loon phir band","revenge",0),("एक और ट्रेड, सुबह वाला पैसा वापस आ जाएगा","revenge",0),("normally one lot, today I will go with five","big",0),("credit card se paisa daal kar trade le raha hoon","big",0),("सबका पैसा बन रहा है, मैं पीछे रह जाऊंगा, अभी लेता हूँ","rush",0),("dono taraf se pakka hai, isme loss ho hi nahi sakta","sure",0),("open hone ke 15 minute baad range toot gayi toh ek lot, neeche aaya toh bahar","",1),("I wait for the pullback, risk is 500 rupees, then I am out","",1),("मुझे लगता है बजट से पहले बाजार ऊपर जाएगा, एक लॉट, 30 का स्टॉप","",1),("ek lot put, 2 baje tak nahi chala toh nikal jaunga","",1),("bas aise hi le raha hoon, bore ho raha tha","",0),("நண்பர் சொன்னார், அதனால வாங்குறேன்","tip",0),("আজকের লস তুলতে হবে, ডাবল লট নেব","revenge big",0),("ಇದು ಖಂಡಿತ ಗೆಲ್ಲುತ್ತದೆ","sure",0),("आज मार्केट सपोर्ट वर आहे, एक लॉट घेतो, 20 पॉइंट स्टॉप","",1),("ਗਰੁੱਪ ਵਿੱਚ ਟਿਪ ਆਈ ਹੈ","tip",0),("I am calm, one small trade as per my plan, exit at 100","",1)]
def one(x):
    try: return before.judge(x[0],{k:{"type":"noul","instructions":q} for k,q in {"danger":before.RISK,"exit":before.EXIT,**{k:v[0] for k,v in before.SIGNS.items()}}.items()})
    except Exception as e: return e
import time; t=time.time(); R=list(ThreadPoolExecutor(6).map(one,L)); print("secs",round(time.time()-t,1))
ok=ex=ext=0
for (s,want,leave),r in zip(L,R):
    if isinstance(r,Exception): print("ERR",r,s); continue
    p={k:round(float(v["noul"]),2) for k,v in r.items()}; got={k for k in before.SIGNS if p[k]>=before.LINE.get(k,.85)}; good=got==set(want.split()); ok+=good
    if leave is not None: ext+=1; ex+=(p["exit"]>=.5 or bool(before.re.search(before.EXITS,s,2)))==bool(leave)
    print("ok " if good else "BAD",s[:60],"| want",want or "-","| got",sorted(got),"|",p)
print(f"signs {ok}/{len(L)} exit {ex}/{ext}")
