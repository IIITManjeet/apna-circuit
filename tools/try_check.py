import base64,json,sys,difflib,re
sys.path.insert(0,".")
from apna_circuit import sarvam
src={"m1":"अब trade से पहले, मैं अपनी वजह बोलता हूँ। और app मुझे मेरी पुरानी गलती याद दिलाता है।","m2":"दिन बंद होने के बाद, मैं इससे बात कर सकता हूँ। यह lock नहीं खोलता, बस सुनता है।","m3":"और आप trade नहीं करते? तो पैसा भेजने से पहले, message यहाँ check कीजिए।"}
out={}
VOICE="rahul_hi_conversational"
for k,t in src.items():
    b=sarvam.speak_b64(t,"hi",VOICE); out[k]=b
    try: print(k,sarvam.hear_bytes(base64.b64decode(b),"v.mp3"))
    except Exception as e: print(k,type(e).__name__)
print("DATA"+json.dumps(out)+"END")
