import sys; sys.path.insert(0,'.')
from concurrent.futures import ThreadPoolExecutor
from apna_circuit import check,limit,sarvam
run=ThreadPoolExecutor(4).submit
for t in ["Paisa receive karne ke liye QR scan karke PIN daaliye.","Hi Mummy, my phone broke, this is my new number. Please send 25,000 urgently, I will explain later.","This is CBI officer Sharma. Stay on video call and transfer money to RBI verification account.","HDFC Bank: Rs 5,000 debited from a/c XX1234. Not you? Call 18002586161.","Mummy ko 2000 bhej dena please, dawai leni hai.","SEBI warns investors: do not deal with unregistered entities promising guaranteed returns."]:
    d=check.look(t,True); print(d["level"],[s["sign"] for s in d["signs"]],d["ai"],t[:50])
for t in ["bhai pehle 1.5k ka loss hua, fir 800 kamaya, fir do baar loss 2000 aur 3200","1200 2500 1800 ka loss"]: print(limit.from_words(t,True,run).get("amounts"),t)
r=sarvam.understand("Agar do loss hue toh band, kyunki bachchon ki fees hai","hi",run); print(r[0].max_losses,r[1])
