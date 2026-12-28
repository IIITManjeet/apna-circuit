import sys,time; sys.path.insert(0,'.')
from concurrent.futures import ThreadPoolExecutor
from apna_circuit import check,sarvam,told
run=ThreadPoolExecutor(4).submit
S=["Congratulations! You are selected for SEBI registered VIP desk. Deposit 25000 for confirmed upper circuit stock tomorrow",
"आपका पार्सल ड्रग्स के साथ पकड़ा गया है। वीडियो कॉल पर रहें और किसी को न बताएं, नहीं तो गिरफ्तारी होगी",
"Withdrawal karne ke liye pehle 18% tax jama karein, tabhi paisa release hoga",
"Rate hotels on Google and earn 3000 daily. First pay 1000 joining, get 1400 back",
"Scan this QR and enter your UPI PIN to receive 5000 cashback",
"உங்கள் வங்கி கணக்கு இன்று முடக்கப்படும். KYC புதுப்பிக்க இந்த லிங்கை அழுத்தவும் bit.ly/kyc-24",
"నా దగ్గర ఖచ్చితమైన టిప్ ఉంది, రోజుకు 10% లాభం గ్యారంటీ, ఇప్పుడే 5000 పంపండి",
"IPO allotment confirmed by our institutional account, 5 lakh transfer karo aaj, profit fix hai",
"Mam aapke bete ka accident hua hai, turant 50000 is number par bhejo",
"आज रात 9 बजे बिजली कट जाएगी, तुरंत इस नंबर पर कॉल करें और बिल भरें"]
H=["Rs 2,500 debited from a/c XX1234 on 28-Dec. Not you? Call the number on the back of your card. -HDFC Bank",
"482913 is your OTP for login. Do not share it with anyone. Bank never asks for OTP",
"Your contract note for 28 Dec is ready. Log in to Console to view it.",
"Bhai mujhe lagta hai kal market gir sakta hai, main toh bahar baithunga",
"SEBI warns investors: no one can guarantee returns. Check registration before investing",
"Rent for January is due on the 5th, please send when you can",
"कल शाम को चाय पर मिलते हैं, 5 बजे",
"Your SIP of 1000 will be deducted on 5 Jan. Keep balance in your account.",
"NIFTY closed 120 points lower today as IT shares fell",
"நாளை மதியம் சாப்பிட வீட்டுக்கு வா"]
P=[("Agar do loss hue toh main band kar dunga kyunki bachchon ki fees deni hai",(2,None,None)),("If I lose three thousand rupees today I am done, because it is rent money",(None,3000,None)),
("आज सिर्फ चार ट्रेड लूँगा, क्योंकि ज़्यादा ट्रेड में नुकसान होता है",(None,None,4)),("Teen loss ya paanch hazaar ka nuksaan, jo pehle ho",(3,5000,None)),("dedh hazaar se zyada loss nahi, kasam se",(None,1500,None)),
("இரண்டு நஷ்டம் ஆனால் நிறுத்திவிடுவேன், இது வீட்டு பணம்",(2,None,None)),("రెండు నష్టాలు వస్తే ఆపేస్తాను",(2,None,None)),("দুটো লস হলে বন্ধ করে দেব",(2,None,None)),("दोन लॉस झाले की थांबणार",(2,None,None)),
("one loss and I am out",(1,None,None)),("aaj market accha lag raha hai",(None,None,None)),("₹2,000 ka loss ya 11 baje, jo pehle",(None,2000,None))]
def go(f,*a):
    for _ in range(2):
        try: return f(*a)
        except Exception as e: r=f"ERR {type(e).__name__} {str(e)[:60]}"; time.sleep(2)
    return r
for tag,L in (("SCAM",S),("FINE",H)):
    for t in L:
        d=go(check.look,t,True); print(tag,"|",t[:52],"|",d if isinstance(d,str) else {k:v for k,v in d.items() if k in("level","signs","doubt","unsure","live")} and (d.get("level"),[x if isinstance(x,str) else x.get("id",x.get("key",x)) for x in d.get("signs",[])]),flush=True)
for t,w in P:
    r=go(sarvam.understand,t,"hi",run); 
    g=r if isinstance(r,str) else (r[0].max_losses,None if r[0].max_daily_loss is None else int(r[0].max_daily_loss),r[0].max_trades)
    print("PROMISE ok " if g==w else "PROMISE BAD",t[:60],"| want",w,"| got",g,getattr(r[0],"stop_time","") if not isinstance(r,str) else "",flush=True)
