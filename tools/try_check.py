import sys; sys.path.insert(0,'.')
from apna_circuit import told
R=told.ANY_DAY.split(' One loss or profit word can cover')[0]+told.ANY_DAY.split('is two losses of 600.')[1]
C=[("bhai pehle 1.5k ka loss hua nifty mein, fir 800 kamaya, fir do baar loss 2000 aur 3200, last mein 500 profit",[-1500,800,-2000,-3200,500]),
("1500rs gaya, phir 700rs ka fayda",[-1500,700]),("My capital is 50000. 500 lost, then 900 profit",[-500,900]),("do baar loss 2000 aur 3200",[-2000,-3200]),("lost 500 and 700, then made 300",[-500,-700,300]),
("500, 700 aur 900 ka nuksaan, phir 400 ka fayda",[-500,-700,-900,400]),("won 400 and 600, lost 1000 twice",[400,600,-1000,-1000]),
("subah 1200 aur 800 ka fayda, phir 3000 gaya",[1200,800,-3000]),("teen loss hue 400, 650, 900 aur ek profit 1500",[-400,-650,-900,1500]),
("pehle 700 gaya aur phir 1100 kamaya",[-700,1100]),("500 loss aur 800 profit",[-500,800]),("800 profit 500 loss 300 profit",[800,-500,300]),
("दो बार नुकसान 2000 और 3200, फिर 500 का फायदा",[-2000,-3200,500]),("రెండు సార్లు నష్టం 2000, 3200, తర్వాత 500 లాభం",[-2000,-3200,500]),
("இரண்டு முறை நஷ்டம் 2000, 3200, பிறகு 500 லாபம்",[-2000,-3200,500]),("made 900, then lost 400 and 650, then made 200 and 300",[900,-400,-650,200,300]),
("600 lost, then 900 profit, then 1,200 lost, then 2,500 lost",[-600,900,-1200,-2500]),("do trade, kul 900 ka loss",[-450,-450]),("24500 CE mein 500 ka loss, phir 24600 PE mein 700 ka fayda",[-500,700]),("aaj 1100 loss, 300 profit, 450 loss",[-1100,300,-450]),("do baar 1100 aur 1700 ka profit, ek baar 900 loss",[1100,1700,-900])]
for name,P in (("limit page",told.ANY_DAY),):
    ok=n=0
    for t,w in C:
        for _ in range(1):
            try: g=told.find(t,P)[0]
            except Exception as e: g=type(e).__name__
            n+=1; ok+=g==w
            if g!=w: print(name,'|',t,'|',g)
    print(name,ok,'/',n,flush=True)
