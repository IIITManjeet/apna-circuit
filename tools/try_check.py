import sys,base64,os
sys.path.insert(0,'.')
from apna_circuit import sarvam as S
W={"N":"anand_hi_documentary","A":S.VOICE,"M":"roopa_hi_companion","P":"ishita_enhi_companion"}
# id, who, Devanagari, English subtitle
L=[
("n1","N","अमन ने घर पर किसी को नहीं बताया।","Aman has told no one at home."),
("n2","N","सुबह नौ सौ रुपये गए थे। सोचा, एक और trade में वापस आ जाएंगे। फिर, एक और।","He lost ₹900 in the morning. One more trade would win it back. Then one more."),
("m1","M","खाना ठंडा हो रहा है।","Dinner is getting cold."),
("a1","A","हाँ, बस दो मिनट।","Yes, just two minutes."),
("n3","N","अमन की कहानी हमने बनाई है। ये आंकड़े, नहीं।","We made up Aman's story. Not these numbers."),
("n4","N","पिछले वित्त वर्ष में, F&O trade करने वाले हर दस में से लगभग नौ लोग, घाटे में रहे।","Last financial year, nearly nine in ten people trading F&O lost money."),
("n5","N","औसतन, एक लाख सत्रह हज़ार रुपये। किसी की फ़ीस। किसी का किराया।","On average, ₹1.17 lakh each. Someone's fees. Someone's rent."),
("n6","N","हम नुकसान छुपा लेते हैं। कहते हैं, कल recover कर लेंगे।","We hide our losses. We say, tomorrow I'll win it back."),
("n7","N","और सबसे ज़्यादा अकेले तब होते हैं, जब किसी की सबसे ज़्यादा ज़रूरत होती है।","And we are most alone just when we need someone most."),
("n8","N","अब सोचिए, वही सुबह, थोड़ी अलग।","Now imagine that same morning, a little different."),
("a2","A","अगर दो loss हुए, तो मैं रुक जाऊंगा। ये घर का पैसा है।","If I take two losses, I will stop. This is my family's money."),
("n9","N","उसने ये किसी app से नहीं, खुद से कहा।","He didn't promise an app. He promised himself."),
("n10","N","दूसरा loss। और फ़ोन बजता है।","The second loss. And the phone rings."),
("q1","P","अब क्या बदल गया?","What has changed now?"),
("a3","A","बस एक और trade...","Just one more trade…"),
("q2","P","सुबह आपने खुद कहा था, ये घर का पैसा है। कल सुबह, खुद से इस वक्त के बारे में क्या कहना चाहेंगे?","This morning you said: this is my family's money. What would you want to tell yourself tomorrow?"),
("a4","A","ठीक है। आज के लिए बस।","Okay. That's enough for today."),
("n11","N","चौथा trade नहीं हुआ। दो हज़ार दो सौ पचास रुपये, घर पर रहे।","The fourth trade never happened. ₹2,250 stayed home."),
("n12","N","नए हैं? पहले सीखिए, नकली पैसे से।","New to this? Learn first, with pretend money."),
("n13","N","Tip आई है? पैसे देने से पहले, जाँच लीजिए।","Got a tip? Check it before you pay."),
("n14","N","पुराने खिलाड़ी हैं? देखिए, loss के बाद की जल्दबाज़ी कितने की पड़ी।","Trading for years? See what rushing after a loss has cost you."),
("n15","N","और मन भारी हो, तो trading की बात वहीं रुक जाती है। और मदद का number सामने आता है।","And if your heart is heavy, the trading talk stops. A helpline comes up instead."),
("n16","N","ये कोई tip नहीं देता। ये आपको, आपकी ही बात याद दिलाता है।","It gives no tips. It reminds you of your own words."),
("n17","N","नए लोगों का सहारा। पुराने लोगों का साथी।","A guide for beginners. A companion for the experienced."),
("n18","N","अपना सर्किट। आपकी अपनी आवाज़, अगले गलत trade से पहले।","Apna Circuit. Your own voice, before the next bad trade."),
("s0","N","और इसके पीछे है, Sarvam.","And behind it is Sarvam."),
("s1","N","Saaras सुनता है।","Saaras listens."),
("s2","N","Sarvam एक सौ पाँच B, मतलब समझता है।","Sarvam-105B understands."),
("s3","N","Prism, ख़तरा पहचानता है।","Prism spots the danger."),
("s4","N","और Bulbul, बोलता है। हर आवाज़ जो आपने अभी सुनी, Bulbul की थी।","And Bulbul speaks. Every voice you just heard was Bulbul."),
("r0","N","और सात साथी। हर एक का एक काम।","And seven more. Each has one job."),
("r1","N","Document AI, screenshot पढ़ता है।","Document AI reads a screenshot."),
("r2","N","मयूरा, मुश्किल भाषा में मदद करता है।","Mayura helps with a hard language."),
("r3","N","Dictate, गलती को साफ़ note बनाता है।","Dictate turns a mistake into a clean note."),
("r4","N","Token Factory, पुरानी गलती याद दिलाता है।","Token Factory reminds you of an old mistake."),
("r5","N","Voice Agents, limit के बाद आपसे बात करते हैं।","Voice Agents talk with you after the limit."),
("r6","N","Content Studio की voice cloning, जवाब आपकी आवाज़ में देती है।","Content Studio's voice cloning answers in your voice."),
("r7","N","और Cowork, आपके लिए tip जाँचता है।","And Cowork checks a tip for you."),
]

L=[x for x in L if x[0][0]=='r']

os.makedirs('/tmp/voices',exist_ok=True)
for i,w,t,e in L:
    ok=None
    for extra in ({"model":"bulbul:v4","pace":0.92},{"model":"bulbul:v4"},{"model":"bulbul:v4-flash"}):
        try:
            b=S._pick(S._post("/text-to-speech",json={"text":t,"language_code":"hi-IN","speaker":W[w],"output_audio_codec":"mp3",**extra}),"audios",0);ok=extra;break
        except Exception as x: err=str(x)[:90]
    if not ok: print(i,"FAILED",err);continue
    d=base64.b64decode(b);open(f'/tmp/voices/{i}.mp3','wb').write(d)
    print(i,ok,len(d),S.hear_bytes(d,"a.mp3"))

import json,glob
json.dump({os.path.basename(f)[:-4]:base64.b64encode(open(f,'rb').read()).decode() for f in glob.glob('/tmp/voices/*.mp3')},open('/tmp/voices.json','w'))
