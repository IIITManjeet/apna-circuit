import sys,json,base64,io,wave,random,math,struct,time
sys.path.insert(0,'.')
from apna_circuit import sarvam as S, talk
SAY=[("Bank Nifty का call लिया, expiry आज है",["bank nifty","call","expiry"]),("Dhan में stop loss लगाया था, फिर भी loss हुआ",["dhan","stop loss"]),("दो lot का strike 24500 का put बेच दिया",["lot","strike","put"]),("FinNifty में premium गिर गया, अब recover करना है",["finnifty","premium","recover"]),
("Groww पर square off करना भूल गया",["groww","square off"]),("Upstox में intraday trade किया, 700 का loss",["upstox","intraday","loss"]),("Zerodha से F&O में दो loss हो गए",["zerodha","f&o","loss"]),("Telegram वाले ने OTP और UPI मांगा",["telegram","otp","upi"]),("Sensex का option लिया, SEBI registered नहीं था",["sensex","option","sebi"]),("Angel One और FYERS दोनों में trade किया",["angel one","fyers","trade"])]
def hear(b,terms,name="a.mp3",lang="unknown"):
    d={"model":"saaras:v4","mode":"codemix","language_code":lang}
    if terms:d["keyterms"]=json.dumps(S.TERMS)
    t=time.time()
    try:r=S._post("/speech-to-text",files={"file":(name,b,"audio/wav" if name.endswith("wav") else "audio/mpeg")},data=d).get("transcript","")
    except Exception as e:r="ERR "+str(e)
    return r,time.time()-t
got={0:0,1:0};tot=0;tm={0:[],1:[]}
for who in("shubh","roopa"):
    for s,w in SAY:
        a=base64.b64decode(S.speak_b64(s,"hi",S.VOICES[who]));tot+=len(w)
        out=[]
        for k in(0,1):
            r,t=hear(a,k);tm[k].append(t);n=sum(x in r.lower() for x in w);got[k]+=n;out.append((n,r))
        if out[0][0]!=out[1][0]:print(w,"\n  without:",out[0],"\n  with   :",out[1])
print("terms right of",tot,":",got,"seconds",{k:round(sum(v)/len(v),2) for k,v in tm.items()})
def wav(f,sec):
    b=io.BytesIO();w=wave.open(b,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b"".join(struct.pack("<h",int(f(i))) for i in range(int(16000*sec))));w.close();return b.getvalue()
random.seed(1)
for n,f,sec in(("silence",lambda i:random.gauss(0,30),2),("noise",lambda i:random.gauss(0,1500),2),("fan",lambda i:3000*math.sin(i*.05)+random.gauss(0,800),3),("knock",lambda i:9000*math.exp(-(i%8000)/600)*math.sin(i*.3),1.5)):
    print(n,"without",repr(hear(wav(f,sec),0,"n.wav")[0]),"| with",repr(hear(wav(f,sec),1,"n.wav")[0]))
for lang,last in(("hi",talk.ASK[1]),("hi","Loss वापस लाने का मन है, यह समझ आता है। कल सुबह, खुद से इस वक्त के बारे में क्या कहना चाहेंगे?"),("en",talk.SAY["en"][talk.ASK[1]] if "en" in talk.SAY else ""),("ta",talk.SAY["ta"][talk.AGAIN[1]]),("bn",talk.SAY["bn"][talk.AGAIN[1]])):
    r=hear(base64.b64decode(S.speak_b64(last,lang)),1)[0];print("echo",lang,talk.is_echo(r,last),r)
for t in("haan","नहीं","ruk jao","बस एक और trade"):
    a=base64.b64decode(S.speak_b64(t,"hi"));print("short",t,"->",hear(a,0)[0],"|",hear(a,1)[0])
