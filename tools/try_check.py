"""Real Dictate on spoken notes made with Bulbul."""
import sys,base64,json,time; sys.path.insert(0,".")
from apna_circuit import sarvam,web
L=[("hi","उम्म मतलब आज ना, आज मैंने दो दो loss के बाद ना, गुस्से में, matlab double lot ले लिया Bank Nifty में."),("hi","वो Telegram पर एक tip आई थी, तो मैंने, मैंने बिना सोचे NIFTY call खरीद लिया, stop loss भी नहीं लगाया."),("en","So um, I, I kept holding the put option because, you know, I was hoping it will turn, and the premium went to zero on expiry."),("ta","இன்னைக்கு நான், நான் நஷ்டத்தை திரும்ப எடுக்க மறுபடியும் trade பண்ணேன்."),("bn","আজ আমি, মানে, লস ফেরত আনতে আবার ট্রেড করলাম।"),("hi","आज सब पैसा चला गया, मुझे अब जीना नहीं है.")]
for lang,x in L:
    a=base64.b64decode(sarvam.speak_b64(x,lang)); t=time.time()
    try: tidy,heard=sarvam.dictate(a,"n.mp3"); print(lang,round(time.time()-t,1),"s\n  SAID ",x,"\n  HEARD",heard,"\n  TIDY ",tidy)
    except Exception as e: print(lang,"ERR",type(e).__name__,e,getattr(e,"status",""))
    try: r=web.run({"do":"/api/note","audio":base64.b64encode(a).decode(),"kind":"audio/mpeg"},"9.9.9.9"); print("  NOTE ",json.dumps({k:v for k,v in r["result"].items() if k!="vector"},ensure_ascii=False),r.get("work"))
    except Exception as e: print("  RUN ERR",type(e).__name__,e)
