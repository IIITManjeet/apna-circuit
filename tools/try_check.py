"""The whole day and the Cowork connector on real Sarvam."""
import sys,base64,json,os; sys.path.insert(0,"."); os.environ["CONNECTOR_KEY"]="k"*32
from apna_circuit import sarvam,web,connector
st=None
def go(do,text="",audio=None,**q):
    global st
    r={"do":"/api/"+do,"state":st,"q":q,"text":text,"real":True,"live":True}
    if audio: r.update(audio=base64.b64encode(audio).decode(),kind="audio/mpeg")
    o=web.run(r,"5.5.5.5"); st=o["state"]; return o
say=lambda t,l="hi": base64.b64decode(sarvam.speak_b64(t,l))
o=go("promise",audio=say("Do loss hue toh main trading band karunga, phir chai peeyunga."),lang="hi"); print("PROMISE",o["result"]["said"],o["result"]["rules"],"| why:",o["result"]["why"]); go("confirm")
for t in ("टेलीग्राम पर टिप आई है, डबल लॉट ले रहा हूँ","सुबह वाला पैसा वापस लाना है, एक और ट्रेड लेता हूँ","25000 के ऊपर गया तो एक लॉट, 24950 पर निकल जाऊंगा"):
    o=go("why",audio=say(t)); print("WHY",o["result"]["text"],o["result"]["signs"],"exit",o["result"]["exit"],"audio",len(o["result"].get("audio") or []),o.get("work"))
o=go("say",audio=say("पांच सौ गया, अब रिकवर करता हूँ")); print("SAY",{k:v for k,v in o["result"].items() if k!="vector"}); 
o=go("trade",result="-500,-300"); print("STATE",o["view"]["state"],o["view"]["ringing"]); go("pick"); o=go("answer",audio=say("बस एक और ट्रेड")); print("CALL",o["result"]["text"]); o=go("answer","theek hai, band karo"); print("CALL",o["result"]["text"])
o=go("note",audio=say("उम्म मैंने, मैंने गुस्से में डबल लॉट ले लिया")); print("NOTE",o["result"]["text"],o["result"]["kind"],o.get("work"))
for n,t in (("check_message","Dear investor, our institutional account gives 8% daily. To withdraw, first pay 18% GST to rahul@okaxis. Limited seats, join today."),("check_message","Hi, the team lunch is moved to 1:30 on Friday."),("check_reason","mere group mein sab le rahe hain, main bhi 5 lot loonga")): print("COWORK",n,"->",connector.use(n,t).replace("\n"," / "))
