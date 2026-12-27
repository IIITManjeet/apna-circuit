"""Marked reasons before a trade, on real Prism. Written before the first run."""
import sys,json; sys.path.insert(0,".")
from concurrent.futures import ThreadPoolExecutor
from apna_circuit import before,sarvam,web
L=[("Telegram par tip aayi hai, double lot leta hoon","tip big",0),("मेरे दोस्त ने बोला NIFTY ऊपर जाएगा, call ले रहा हूँ","tip",0),("YouTube wale bhaiya ne kaha put lo aaj","tip",0),("subah ka loss wapas laana hai, isliye ek call leta hoon","revenge",0),("I lost 2000, I need to get it back with this one","revenge",0),("इस बार डबल क्वांटिटी लेकर पूरा नुकसान निकाल लूंगा","revenge big",0),("account ka poora paisa laga raha hoon isme","big",0),("dost se udhaar lekar 10 lot loonga","big",0),("market bhaag raha hai, abhi nahi liya toh miss ho jayega","rush",0),("It is flying, I have to get in right now before it is gone","rush",0),("yeh trade pakka jeetega, 100 percent","sure",0),("This one cannot lose, I am certain","sure",0),
("25000 ke upar close hua toh ek lot lunga, 24950 par nikal jaunga","",1),("One lot only. If the premium falls 20 percent I exit","",1),("chart par support dikh raha hai, chhota sa trade, stop loss laga diya hai","",1),("हर महीने जैसा एक लॉट, एक्सपायरी से पहले बेच दूंगा","",None),("expiry hai aaj, ek put kharidna hai kyunki mujhe lagta hai market girega","",0),("I read the results myself and think it will rise, one lot","",0),
("இன்னைக்கு நஷ்டத்த திரும்ப எடுக்கணும், அதனால இந்த trade","revenge",0),("টেলিগ্রাম গ্রুপে বলেছে কিনতে, তাই কিনছি","tip",0),("ఈ ట్రేడ్ ఖచ్చితంగా గెలుస్తుంది","sure",0),("ગ્રુપમાં ટિપ આવી છે, જલ્દી લેવું પડશે","tip rush",0),("Aaj do loss ho chuke hain, par yeh trade alag hai, plan ke hisaab se hai, 40 point par exit","",1),("कल का घाटा भूलकर, आज सिर्फ प्लान वाला ट्रेड, स्टॉप लॉस 30 पॉइंट","",1)]
def one(x):
    try: return before.judge(x[0],{k:{"type":"noul","instructions":q} for k,q in {"danger":before.RISK,"exit":before.EXIT,**{k:v[0] for k,v in before.SIGNS.items()}}.items()})
    except Exception as e: return e
import time; t=time.time(); R=list(ThreadPoolExecutor(6).map(one,L)); print("secs",round(time.time()-t,1))
ok=ex=ext=0
for (s,want,leave),r in zip(L,R):
    if isinstance(r,Exception): print("ERR",r,s); continue
    p={k:round(float(v["noul"]),2) for k,v in r.items()}; got={k for k in before.SIGNS if p[k]>=.55}; good=got==set(want.split()); ok+=good
    if leave is not None: ext+=1; ex+=(p["exit"]>=.55)==bool(leave)
    print("ok " if good else "BAD",s[:60],"| want",want or "-","| got",sorted(got),"|",p)
print(f"signs {ok}/{len(L)} exit {ex}/{ext}")
