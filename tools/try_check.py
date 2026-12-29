import sys,base64,os,json,time
sys.path.insert(0,'.')
from apna_circuit import sarvam as S
T={"mixed":"Sarvam one-oh-five B समझता है।","digits":"Sarvam 105B समझता है।","hindi":"Sarvam एक सौ पाँच B समझता है।","saathi":"और सात साथी। हर एक का एक काम।","long":"सुबह आपने खुद कहा था, ये घर का पैसा है। कल सुबह, खुद से इस वक्त के बारे में क्या कहना चाहेंगे?"}
out={};tm=[]
for v in("anand_hi_documentary","shubh_enhi_companion","roopa_hi_companion"):
    for k,t in T.items():
        a=time.time()
        try:b=S._pick(S._post("/text-to-speech",json={"text":t,"language_code":"hi-IN","speaker":v,"model":"bulbul:v4-flash","output_audio_codec":"mp3"}),"audios",0)
        except Exception as e:print(v,k,"ERR",str(e)[:120]);continue
        d=time.time()-a;tm.append((k,d));raw=base64.b64decode(b);out[f"{k}-{v.split('_')[0]}"]=b;print(v,k,round(d,2),"s",len(raw),"|",S.hear_bytes(raw,"a.mp3"))
print("mean s",round(sum(d for _,d in tm)/len(tm),2),"min",round(min(d for _,d in tm),2),"max",round(max(d for _,d in tm),2))
try:S._post("/text-to-speech",json={"text":"नमस्ते","language_code":"hi-IN","speaker":"anand_hi_documentary","model":"bulbul:v4","output_audio_codec":"mp3"});print("v4 works")
except Exception as e:print("v4:",str(e)[:200])
json.dump(out,open('/tmp/voices.json','w'))
