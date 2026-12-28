"""Writes the landing, lesson and notes pages:  python tools/pages.py"""
import html,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from apna_circuit import limit
R=Path(__file__).resolve().parent.parent/"apna_circuit"
SAMPLE=html.escape(json.dumps(limit.from_file((R.parent/"sample_trades.csv").read_text(encoding="utf-8")),separators=(",",":")))        # worked out by the same engine, when the pages are built
ONE_DAY=html.escape(json.dumps(limit.from_amounts("-900,675,-1050,-2250"),separators=(",",":")))        # 21 December in the same file
def page(name,title,desc,cur,body,scripts):
    nav="".join(f'<a href="{u}"{" aria-current=page" if u==cur else ""} data-h="{h}">{e}</a>' for u,e,h in (("/learn","Learn","Seekhiye"),("/app","Practise","Practice"),("/notes","Mistakes","Galtiyan"),("/check","Check","Check")))
    body=body.replace('<main','<main id="main"',1)
    (R/f"{name}.html").write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://apna-circuit-tau.vercel.app/static/share.jpg?v=2">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/static/logo.svg" sizes="any" type="image/svg+xml"><link rel="manifest" href="/static/site.webmanifest"><link rel="apple-touch-icon" href="/static/logo-180.png">
<link rel="stylesheet" href="/static/type.css"><link rel="stylesheet" href="/static/site.css">
</head>
<body>
<a class="skip" href="#main" data-h="Seedhe content par">Skip to content</a>
<header class="top"><div class="in"><a class="brand" href="/">Apna Circuit</a><nav aria-label="Main">{nav}</nav><button id="tongue" type="button">Hinglish</button><a class="me" id="me" href="/profile"{" aria-current=page" if cur=="/profile" else ""} aria-label="Your profile"><img src="/static/i-person.svg" width="44" height="44" alt=""></a></div></header>
{body}
<footer><div class="in"><p data-h="Yeh sikhane ke liye hai, investment advice nahi. Hum koi tip, call ya market ka andaza nahi dete.">This is for learning. It is not investment advice, and we give no tips, calls or market views.</p>
<p data-h="Practice market mein pretend paisa hai. Koi asli broker juda nahi hai. Humne abhi yeh saabit nahi kiya ki isse aadat badalti hai.">The practice market uses pretend money and no real broker is connected. We have not yet shown that it changes habits.</p>
<p><a href="/limit" data-h="Aapki limit kitna bachati?">What would your limit have kept?</a></p>
<p><a href="/community" data-h="Bataiye kya theek nahi laga">Tell us what did not work</a></p>
<p><a href="https://github.com/IIITManjeet/apna-circuit" data-h="Code GitHub par">Code on GitHub</a></p></div></footer>
<script src="/static/site.js"></script><script src="/static/library.js"></script>{scripts}
</body>
</html>
''')
exist=[
("A kill switch in your trading app","Aapke trading app mein kill switch",
 "Several brokers let you block your own trading. Zerodha and Upstox lock a segment for at least 12 hours. Groww locks F&O until 11:59 PM. Close open positions first, and check your own broker’s rules.",
 "Kai broker aapko apni trading band karne dete hain. Zerodha aur Upstox segment ko kam se kam 12 ghante lock karte hain. Groww F&O ko raat 11:59 tak. Pehle khuli position band kijiye, aur apne broker ke rules dekh lijiye.",
 [("Zerodha","https://support.zerodha.com/category/trading-and-markets/nudge/killswitch/articles/what-is-the-kill-switch"),("Upstox","https://upstox.com/help-center/t-261203/"),("Groww","https://groww.in/updates/lock-fno-trading")]),
("An automatic exit at your loss limit","Loss limit par apne aap exit",
 "Some brokers can close your positions when the day’s loss reaches a number you set. Dhan, FYERS, Upstox, Angel One and Groww offer versions of this. Each works differently, so read your broker’s own page. The final loss can be larger than your number.",
 "Kuch broker din ka loss aapki limit par pahunchte hi position band kar sakte hain. Dhan, FYERS, Upstox, Angel One aur Groww mein aisa feature hai. Har ek alag tarah chalta hai, isliye apne broker ka page padhiye. Aakhri loss aapki limit se zyada ho sakta hai.",
 [("Comparison of brokers, October 2026","https://onetradejournal.com/brokers/pnl-based-exit-and-loss-limits")]),
("SEBI Check, before you send money","Paisa bhejne se pehle SEBI Check",
 "Type the UPI ID or bank account of a broker or adviser, and SEBI tells you if it belongs to a registered one.",
 "Broker ya adviser ka UPI ID ya bank account daaliye. SEBI bata dega ki woh registered hai ya nahi.",
 [("SEBI Check","https://siportal.sebi.gov.in/intermediary/sebi-check")]),
("SCORES, when a broker does not listen","SCORES, jab broker na sune",
 "Complain to the broker first. If that fails, you can file a complaint with SEBI online, on SCORES.",
 "Pehle broker se shikayat kijiye. Baat na bane, toh SEBI ke SCORES par online shikayat kar sakte hain.",
 [("SCORES","https://scores.sebi.gov.in/")]),
("A free investor exam from SEBI","SEBI ka free investor exam",
 "SEBI’s investor site has free lessons and an online Investor Certification Examination.",
 "SEBI ki investor site par free lessons hain, aur online Investor Certification Examination bhi.",
 [("SEBI investor site","https://investor.sebi.gov.in/")]),
("Trades where you know the largest loss","Aise trade jinka sabse bada loss pehle se pata ho",
 "Buying one option and selling another, of the same kind, expiry and quantity, can cap the loss before you enter. It caps the gain too.",
 "Ek option khareed kar usi kism, expiry aur quantity ka doosra bechne se loss pehle se seemit ho sakta hai. Fayda bhi seemit hota hai.",
 [("Lesson: strategies that cap the loss","/learn#spread")]),
("Help when a loss feels too heavy","Jab loss ka bojh zyada lage",
 "Tele-MANAS is the government’s free mental health helpline. Call 14416 at any hour.",
 "Tele-MANAS sarkar ki free mental health helpline hai. Kabhi bhi 14416 par call kijiye.",
 [("Call 14416","tel:14416")]),
]
short=[('lock', 'Lock your own trading for the day.', 'Aaj ke liye apni trading khud lock kijiye.'),
 ('shield', 'Your broker closes the position for you.', 'Broker aapki position band kar deta hai.'),
 ('find', 'Know if the person taking it is registered.', 'Paisa lene wala registered hai ya nahi, jaaniye.'),
 ('tell', 'Take the complaint to SEBI, online.', 'Shikayat SEBI tak le jaaiye, online.'),
 ('exam', 'Learn, then test yourself.', 'Seekhiye, phir khud ko parakhiye.'),
 ('cap', 'Cap the loss before you enter.', 'Trade se pehle hi loss ki seema.'),
 ('help', 'Talk to someone at any hour. It is free.', 'Kisi bhi samay baat kijiye. Free hai.')]
LINKS={"Comparison of brokers, October 2026":"Brokers ki tulna, October 2026","Lesson: strategies that cap the loss":"Lesson: aisi strategy jinmein loss ki had hoti hai","Call 14416":"14416 par call kijiye"}
def ex(i):
    (e,h,pe,ph,links),(icon,se,sh)=exist[i],short[i]
    ls=", ".join(f'<a href="{u}"{"" if u[0] in "/t" else " target=_blank rel=noopener"}{f' data-h="{LINKS[n]}"' if n in LINKS else ""}>{n}</a>' for n,u in links)
    return f'''<li class="card{" care" if icon=="help" else ""}"><div class="txt"><i class="ic" style="--i:url(/static/i-{icon}.svg)"></i><h3 data-h="{h}">{e}</h3><p data-h="{sh}">{se}</p><details><summary data-h="{"Call kijiye" if icon=="help" else "Kaise kaam karta hai"}">{"Call" if icon=="help" else "How it works"}</summary><p data-h="{ph}">{pe}</p><p>{ls}</p></details></div></li>'''
yours=[("listen","If you cannot see the screen","Agar aap screen nahi dekh sakte","Every lesson can be read aloud, and it tells you what the picture shows. Buttons, prices and results have names for your screen reader.","Har lesson sun sakte hain, aur tasveer mein kya hai, woh bhi bataya jaata hai. Button, daam aur result screen reader ke liye likhe gaye hain."),
("wave","If a chart means nothing to you","Agar chart samajh nahi aata","Press “Hear this chart”. The sound goes up as the price or gain goes up, and down as it falls.","“Chart suniye” dabaiye. Daam ya fayda badhe toh awaaz oonchi hoti hai, gire toh neechi."),
("words","If you cannot hear","Agar aap sun nahi sakte","Everything said on the call is also written on the screen.","Call par jo bhi bola jaata hai, woh screen par likha bhi aata hai."),
("mic","If typing is hard, or speaking is","Agar likhna ya bolna mushkil hai","Say your promise and your notes, or type them. Both work.","Vaada aur notes bol kar bataiye, ya likh kar. Dono chalte hain.")]
# Six scenes of one trading day: a few words each, and the rest is one tap away.
LANGS=[('en', 'English'), ('hi', 'हिन्दी'), ('bn', 'বাংলা'), ('gu', 'ગુજરાતી'), ('kn', 'ಕನ್ನಡ'), ('ml', 'മലയാളം'), ('mr', 'मराठी'), ('od', 'ଓଡ଼ିଆ'), ('pa', 'ਪੰਜਾਬੀ'), ('ta', 'தமிழ்'), ('te', 'తెలుగు')]
def scene(n,pic,e,h,pe,ph,extra=""):
    return f'''<section class="scene6 s{n}"{" id=tip" if n==6 else ""}><div class="in">{pic}<div class="say6"><h2 data-h="{h}">{e}</h2><p class="lead" data-h="{ph}">{pe}</p>{extra}</div></div></section>'''
img=lambda f:f'<img class="pic6" src="/static/{f}.webp" width="900" height="900" loading="lazy" alt="">'
bars='<span class="bars" aria-hidden="true">'+"<i></i>"*9+'</span>'
scenes="".join([
scene(1,img("morning"),"9 am. You make a promise.","Subah 9 baje. Aap vaada karte hain.","“Two losses, and I stop. Then I will have some tea.” Say it in your own words.","“Do loss hue, toh main band. Phir chai.” Apne shabdon mein boliye."),
scene(2,'''<div class="pic6 paper" aria-hidden="true"><small data-h="Aap bole">You said</small><p data-h="“Telegram par tip aayi, double lot leta hoon.”">“I got a tip on Telegram. I will take a double lot.”</p><ul><li data-h="Kisi ki tip par">On a tip</li><li data-h="Aam se bada size">A bigger size than usual</li></ul><b data-h="Ek minute rukiye.">Wait one minute.</b></div>''',"Before a trade, say why.","Trade se pehle, wajah boliye.","It shows the warning signs in your own words. It never tells you what to buy.","Yeh aapke hi shabdon mein khatre ke nishaan dikhata hai. Kya khareedna hai, yeh kabhi nahi batata."),
scene(3,img("tempt"),"“I will win it back.” It hears that.","“Ab recover karunga.” Yeh sun leta hai.","After a loss, one line is enough. If you are chasing, it asks you to pause, early.","Loss ke baad bas ek line. Aap loss ke peeche bhaag rahe hain, toh pehle hi rukne ko kehta hai."),
scene(4,f'''<div class="pic6 duo" aria-hidden="true"><img src="/static/a-bablu.svg" width="160" height="160" loading="lazy" alt="">{bars}<img src="/static/a-grandmother.svg" width="160" height="160" loading="lazy" alt=""></div>''',"Your voice calls. Then someone from home.","Aapki awaaz ka call. Phir ghar ki awaaz.","At your limit the page rings. You hear your morning self, then your mother, if you asked her.","Limit par page bajta hai. Pehle subah wale aap, phir maa, agar aapne unse kaha tha."),
scene(5,img("night"),"Closed. Tell them you kept your word.","Band. Ghar par bata dijiye, vaada nibhaya.","Say what went wrong, and it becomes a clean note. Every day you stop is counted. None is taken away.","Kya galat hua, bol dijiye. Saaf note ban jaata hai. Jis din aap ruke, woh ginti kabhi kam nahi hoti."),
scene(6,'''<div class="pic6 paper" aria-hidden="true"><small data-h="Misaal">Example</small><p>Sir, join our <mark>VIP Telegram group</mark>. <mark>Guaranteed</mark> 5% daily.</p><p><mark>Withdraw karne ke liye pehle 18% tax</mark> jama karein.</p></div>''',"Someone sent a sure tip? Check it first.","Kisi ne pakki tip bheji? Pehle check kijiye.","Paste it or add a screenshot. See the signs of fraud before any money leaves.","Paste kijiye ya screenshot daaliye. Paisa jaane se pehle fraud ke nishaan dekhiye.",'<p><a class="link6" href="/check" data-h="Message check kijiye">Check a message</a></p>')])
home=f'''<main>
<section class="hero"><div class="in">
<div class="what"><h1 data-h="Agle galat trade se pehle, aapki apni awaaz ka call.">Your own voice calls you before the next bad trade.</h1>
<p class="lead" data-h="Options trade karne walon ke liye. Subah limit boliye. Limit lagte hi aapki hi awaaz ka call aata hai, aur app mein din band.">For people who trade options. Say your limit in the morning. When you reach it, your own voice calls you and your day closes in the app.</p>
<p class="ways0"><a class="go" id="go1" href="/app" data-h="Ek minute mein try kijiye">Try it in one minute</a><a id="go2" href="/app?real" data-h="Asli trading din par istemal kijiye">Use it on your real trading day</a></p>
<p class="src" data-h="Pretend paisa. Sign-in nahi. Koi tip nahi.">The trial uses pretend money. No sign-in. No tips.</p>
<div class="tongues" id="tongues" role="group" aria-label="Language of the call">{"".join(f'<button type="button" data-l="{k}" lang="{"or" if k=="od" else k}">{v}</button>' for k,v in LANGS)}</div><p class="src" id="callIn" role="status"></p></div>
<div class="ringing" id="ringing"></div>
</div></section>
<section class="band sun" id="limit"><div class="in"><h2 data-h="Ruk jaate, toh kitna bachta?">What do you save if you stop in time?</h2>
<p class="lead" data-h="Yeh ek banaya hua trading din hai, trade dar trade. Chuniye ki aap kab rukenge.">Here is one made-up trading day, trade by trade. Choose when you stop.</p>
<div class="keptbox" id="kept" data-sample="{ONE_DAY}"></div><p class="sr" id="sayKept" role="status"></p></div></section>
<div id="story">{scenes}</div>
<section class="scene6 end6"><div class="in"><div class="say6"><h2 data-h="Aaj ka vaada abhi boliye.">Make today’s promise now.</h2><p class="ways0"><a class="go" href="/app" data-h="Ek minute mein try kijiye">Try it in one minute</a><a href="/app?real" data-h="Asli trading din par istemal kijiye">Use it on your real trading day</a></p><div id="goon"></div></div></div></section>

<section class="band green"><div class="in"><h2 data-h="FY26 mein har 100 mein se kareeb 88 traders ka loss hua">In FY26, about 88 of every 100 traders lost money</h2>
<div class="hundred" id="hundred" role="img" aria-label="100 candles: 88 falling, 12 rising"></div>
<p class="lead" data-h="Yeh SEBI ki study hai, equity futures aur options mein individual traders par: 87.7% ka net loss, charges ke baad. Average net loss kareeb ₹1.17 lakh.">This is SEBI’s study of individual traders in equity futures and options: 87.7% had a net loss after costs. The average net loss was about ₹1.17 lakh.</p>
<p class="src" style="margin-top:14px"><a href="https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf" target="_blank" rel="noopener">SEBI, August 2026</a></p></div></section>

<details class="more1" id="more"><summary><span class="in"><b data-h="Aur dekhiye">See more</b><span data-h="Asli din, broker ke kill switch, {{n}} lesson, SEBI ki khabrein">Real days, broker kill switches, 13 lessons, news from SEBI</span></span></summary>
<section class="band"><div class="in"><div class="card realday"><div class="txt"><h3 data-h="Apne broker ke saath, asli din par">With your own broker, on a real day</h3><p data-h="Trade apni broker app mein kijiye. Har trade ke baad ek line boliye: “Paanch sau gaya, ab recover karta hoon.” App loss likh leta hai. Shabdon mein loss ka peecha dikhe, toh app limit se pehle hi rukne ko kehta hai, aur aap anumati dein toh aapki hi awaaz mein. Koi key nahi, koi connection nahi.">Trade in your broker’s app. After each trade, say one line: “I lost five hundred, I will recover it now.” The app notes the loss. If your words sound like chasing it, it suggests a pause, even before your limit, in your own voice if you allow it. No key and no connection needed.</p><p data-h="Yeh khud aapki asli trading nahi rok sakta, aur sach aapko hi batana hai.">It cannot stop your real trading by itself, and it depends on you telling the truth.</p><p><a class="go" href="/app?real" data-h="Asli din shuru kijiye">Start a real day</a></p><p><a href="/app?real&amp;sample" data-h="Ya sample broker ke saath dekhiye: trade khud gine jaate hain, kuch likhna nahi padta">Or see it with a sample broker: trades are counted by themselves, with nothing to type</a></p></div></div>
<div class="fit"><div><h3 data-h="Yeh aapke liye hai, agar">It is for you if</h3><ul><li data-h="Aap options khareedte hain, aur apni limit par ruk nahi paate">You buy options, and find it hard to stop at your own limit</li><li data-h="Aap naye hain, aur paisa lagane se pehle samajhna chahte hain">You are new, and want to understand before you put in money</li><li data-h="Kisi ne tip bheji hai, aur aapko shak hai">Someone sent you a tip, and you are not sure about it</li></ul></div>
<div><h3 data-h="Yeh kya nahi hai">What it is not</h3><ul><li data-h="Yeh broker nahi hai, aur kisi broker se juda nahi hai. Yeh aapka paisa na dekh sakta hai, na chhu sakta hai">It is not a broker, and it is not connected to one. It cannot see or touch your money</li><li data-h="Yeh kabhi nahi batata ki kya khareedein">It never tells you what to buy</li></ul></div></div>
</div></section>
<section class="band sun" id="before"><div class="in two"><div><h2 data-h="Khareedne se pehle: samajh aaye, tabhi trade">Before you buy: trade only if you understand the trade</h2>
<p class="lead" data-h="Yeh ticket tab tak BUY nahi karega jab tak aap teen baatein nahi samajhte. Koshish kijiye.">This ticket will not let you buy until you know three things. Try it.</p>
<p class="src" style="margin-top:14px" data-h="NIFTY bharat ki 50 badi companiyon ka index hai. Option ek haq hai, thode samay ke liye, tay daam par.">NIFTY is an index of 50 large Indian companies. An option is a right at a fixed price, for a limited time.</p></div>
<div class="ticket" id="ticket"></div></div></section>


<section class="band sun" id="exist"><div class="in"><h2 data-h="Yeh sab hota hai, par bahut logon ko pata nahi">These exist, and many traders never hear of them</h2>
<ul class="help">{"".join(map(ex,range(len(exist))))}</ul></div></section>

<section class="band" id="library"><div class="in"><h2 data-h="Ek ek sawaal se samjhiye">Learn it one question at a time</h2>
<p class="lead" data-h="{{n}} chhote lesson. Har ek mein ek tasveer aur ek sawaal.">13 short lessons. Each has a picture you can read at a glance, and one question.</p>
<div id="wall"></div></div></section>

<section class="band green"><div class="in two"><div><h2 data-h="Aapki galtiyan, yaad rakhi hui">Your mistakes, remembered</h2>
<p class="lead" data-h="Bol kar ya likh kar bataiye kya galat hua, apni bhasha mein. Notes ka matlab milaya jaata hai, sirf shabd nahi. Wahi galti alag shabdon mein ho, tab bhi dikhegi.">Say or type what went wrong, in your own language. Notes are matched by meaning, not only by words, so the same mistake shows up even when you describe it differently.</p>
<p class="lead" data-h="Notes aapke browser mein rehti hain. Samajhne ke liye har note hamare server se Sarvam ko jaati hai.">Your notes stay in your browser. To be understood, each one passes through our server to Sarvam.</p><a class="go" style="background:var(--sun);color:var(--ink)" href="/notes" data-h="Pehli note likhiye">Write your first note</a></div>
<div class="pair" aria-hidden="true"><div class="card"><small data-h="Misaal, aaj">Example, today</small><p>“2 loss ke baad gussa aa gaya, double lot le liya.”</p></div><div class="card"><small data-h="Misaal, 9 din pehle. Milti-julti galti">Example, 9 days ago. Similar mistake</small><p>“Wanted my money back, so I went bigger.”</p></div></div></div></section>

<section class="band sun" id="yours"><div class="in"><h2 data-h="Apne tareeke se istemal kijiye">Use it your way</h2>
<ul class="ways4">{"".join(f'<li class="card"><div class="txt"><i class="ic" style="--i:url(/static/i-{i}.svg)"></i><h3 data-h="{h}">{e}</h3><p data-h="{sh}">{se}</p></div></li>' for i,e,h,se,sh in yours)}</ul></div></section>

<section class="band" id="news"><div class="in"><h2 data-h="SEBI aur RBI se taaza">Latest from SEBI and RBI</h2>
<p class="lead" data-h="Headlines seedhe unki apni site se. Hum koi raay nahi jodte.">Headlines straight from their own sites. We add no opinion.</p><ul class="news" id="feed"><li data-h="Headlines aa rahi hain">Getting headlines</li></ul></div></section>
</details>
</main>'''.replace("{n}","13")
page("home","Apna Circuit: your own voice calls you before the next bad trade","A practice app for people who trade options. Say your loss limit in the morning. When you reach it, your own voice calls you and trading closes for the day.","/",home,'<script src="/static/figures.js"></script><script src="/static/home.js"></script><script src="/static/ears.js"></script><script src="/static/limit.js"></script>')
page("check","Check before you pay | Apna Circuit","Paste or say a trading tip or payment request in any Indian language. See which known fraud signs are in it, before you send money.","/check",'''<main>
<section class="band"><div class="in"><h1 data-h="Paisa bhejne se pehle, check kijiye">Check before you pay</h1>
<p class="lead" data-h="Kisi ne tip, group ka link ya payment ka message bheja? Yahan paste kijiye, ya apni bhasha mein bataiye.">Did someone send a tip, a group link or a payment request? Paste it here, or tell us in your language.</p>
<form class="write" id="form" onsubmit="return false"><textarea id="text" aria-label="The message" data-ph="Message yahan paste kijiye"></textarea>
<div class="row"><button class="go" id="go" data-h="Yeh message check kijiye">Check this message</button><button class="plain" type="button" id="mic" data-h="Bol kar bataiye">Say it instead</button><button class="plain" type="button" id="shot" data-h="Screenshot daaliye">Use a screenshot</button><button class="plain" type="button" id="try" data-h="Ek misaal dekhiye">Try an example</button><input type="file" id="file" accept="image/*" hidden></div>
<p class="src" data-h="Screenshot jaisa hai waisa Sarvam ko jaata hai, aur Sarvam use 45 din tak rakhta hai. Koi private cheez ho, toh pehle kaat dijiye.">A screenshot goes to Sarvam as it is, and Sarvam keeps it for up to 45 days. Crop out anything private first.</p>
<p id="say" role="status"></p></form>
<button class="paid" type="button" id="paid" aria-expanded="false" aria-controls="help" data-h="Maine paisa bhej diya hai">I have already sent money</button>
<div id="help" class="card help1930" hidden><div class="txt"><h2 tabindex="-1" data-h="Abhi yeh kijiye">Do this now</h2><ol>
<li data-h="Aur paisa mat bhejiye, chahe woh kahein ki isse paisa wapas milega.">Do not send more, even if they say it will release your money.</li>
<li><a class="go red" href="tel:1930" data-h="1930 par call kijiye">Call 1930</a><span data-h="Sarkari cyber fraud helpline. Jitni jaldi call, paisa rukne ka utna behtar mauka.">The government’s cyber fraud helpline. The sooner you call, the better the chance of stopping the money.</span></li>
<li data-h="Apne bank ko call kijiye. Number card ke peeche ya bank ki official app se lijiye.">Call your bank. Take the number from your card or the bank’s own app.</li>
<li><span><a href="https://cybercrime.gov.in" target="_blank" rel="noopener">cybercrime.gov.in</a> <span data-h="par shikayat darj kijiye.">is where you file the complaint.</span></span></li>
<li data-h="Chat, screenshot aur transaction number sambhal kar rakhiye. Kuch delete mat kijiye.">Keep the chats, screenshots and transaction numbers. Delete nothing.</li></ol>
<p><span data-h="Yeh aapki galti nahi hai. Mann bhaari ho, toh Tele-MANAS se baat kijiye:">This is not your fault. If it feels heavy, talk to Tele-MANAS:</span> <a href="tel:14416"><b>14416</b></a></p></div></div>
<div id="account" hidden></div>
<div id="found"></div>
<p class="src" style="margin-top:34px;max-width:70ch" data-h="Message hamare server se Sarvam ko jaata hai. Likhe message mein jo phone, account aur UPI pehchaan paate hain, unhe pehle chhupate hain. Kuch chhoot sakta hai. Jab tak aap khud save karna na chunein, hum kuch save nahi karte. Awaaz jaisi hai waisi jaati hai. Awaaz aur screenshot hum save nahi karte.">The message goes through our server to Sarvam. In typed messages we cover the phone, account and UPI details that we recognise. Some can slip through. We save nothing unless you choose to keep your checks. If you speak, your recording is sent as it is, and we never save it. We do not save screenshots either.</p>
</div></section>
<section class="band sun" id="mine" hidden><div class="in"><h2 data-h="Aapke purane check">Your past checks</h2>
<label class="keep"><input type="checkbox" id="keep"><span data-h="Mere check mere account mein save kijiye">Save my checks in my account</span></label>
<p class="src" data-h="Sirf message aur nateeja save hota hai, phone aur account number chhupa kar, aur aise code se band karke jo sirf aapke paas hai. Awaaz kabhi nahi. Aap jab chahein mita sakte hain.">Only the message and the result are saved, with phone and account numbers covered, and locked with a code that only you have. Never your voice. You can delete them at any time.</p>
<div id="code" class="card codes" hidden></div>
<div id="past"></div><button class="plain" type="button" id="wipe">Delete my account and everything in it</button></div></section></main>''','<script src="/static/vault.js"></script><script src="/static/account.js"></script><script src="/static/ears.js"></script><script src="/static/check.js"></script>')
AV=[("bablu","Bablu","Bablu"),("bun","Woman with a bun","Joode wali"),("turban","Man in a turban","Pagdi wale"),("headscarf","Woman in a headscarf","Hijab wali"),("grandfather","Grandfather","Dada ji"),("grandmother","Grandmother","Dadi ji"),("curls","Curly hair","Ghunghrale baal"),("bob","Red glasses","Laal chashma"),("cap","Blue cap","Neeli topi"),("dark-glasses","Dark glasses","Kaala chashma"),("hearing-aid","Hearing aid","Hearing aid"),("long-hair","Long hair","Lambe baal")]
VO=[("shubh","Shubh","Man. Low and lively","Purush. Bhaari aur zinda awaaz"),("anand","Anand","Man. Clear and slow","Purush. Saaf aur dheemi"),("ishita","Ishita","Woman. Slow and expressive","Mahila. Dheemi, bhaav se bhari"),("roopa","Roopa","Woman. Soft and soothing","Mahila. Naram aur sukoon bhari")]
page("profile","Your profile | Apna Circuit","Choose your picture and the voice that speaks to you.","/profile",f'''<main>
<section class="band"><div class="in"><h1 data-h="Aapki profile">Your profile</h1>
<p class="lead"><span data-h="Yeh sab aapki marzi hai.">This is optional.</span> <a href="/app" data-h="Seedhe practice par jaaiye">Go straight to practice</a></p>
<p id="where" data-h="Sign in karke apni tasveer aur call ki awaaz chuniye. Practice bina sign in ke bhi chalti hai.">Sign in to choose your picture and the voice on your call. Practice works without signing in.</p>
<div id="account" hidden></div>
<form id="prefs" hidden><fieldset class="faces"><legend data-h="Apni tasveer chuniye">Choose your picture</legend><div>{"".join(f'<label><input type="radio" name="avatar" value="{i}"><img src="/static/a-{i}.svg" width="160" height="160" alt=""><span data-h="{h}">{e}</span></label>' for i,e,h in AV)}</div></fieldset>
<fieldset class="tones"><legend data-h="Call par kiski awaaz ho?">Who should speak on the call?</legend><p class="src" data-h="Limit lagne par, vaada bol kar diya ho toh pehle aapki recording bajti hai. Uske baad yeh awaaz aapse baat karti hai.">When you hit your limit, your own recording plays first, if you spoke your promise. Then this voice talks to you.</p><div>{"".join(f'<div class="tone"><label><input type="radio" name="voice" value="{i}"><span><b>{n}</b><small data-h="{h}">{e}</small></span></label><button type="button" class="plain" data-hear="{i}" data-h="Suniye">Listen</button></div>' for i,n,e,h in VO)}</div></fieldset></form>
<p id="saved" role="status"></p>
<p id="mineLink" hidden><a href="/check#mine" data-h="Purane check dekhiye, ya account mitaiye">See your past checks, or delete your account</a></p></div></section></main>''','<script src="/static/account.js"></script><script src="/static/profile.js"></script>')
page("learn","Learn options, one question at a time | Apna Circuit","13 short lessons on options, risk, charges and scams for Indian traders. No tips.","/learn",'<main class="in learn"><div class="road" id="road"></div><nav class="steps" id="steps" aria-label="Lessons"></nav><article class="lesson" id="lesson"></article><section class="all13"><h2 data-h="Saare lesson">All lessons</h2><div id="all"></div></section></main>','<script src="/static/figures.js"></script><script src="/static/voices.js"></script><script src="/static/learn.js"></script><script src="/static/account.js"></script>')
page("notes","My trading mistakes, matched by meaning | Apna Circuit","Write what went wrong in any Indian language and see similar mistakes from before.","/notes",'''<main>
<section class="band" id="new"><div class="in"><h1 data-h="Aaj kya galat hua?">What went wrong today?</h1>
<form class="write" id="form" onsubmit="return false"><textarea id="text" maxlength="500" aria-label="What went wrong" data-ph="2 loss ke baad gussa aa gaya, double lot le liya"></textarea>
<div class="row"><button class="go" id="save" data-h="Note rakhiye">Keep this note</button><button class="plain" type="button" id="mic" data-h="Bol kar bataiye">Say it instead</button><button class="plain" type="button" id="find" data-h="Kya pehle bhi hua hai?">Has this happened before?</button></div>
<p id="say" role="status"></p>
<p class="src" data-h="Notes isi browser mein rehti hain. Samajhne ke liye text ya awaaz hamare server se Sarvam ko jaati hai, hum save nahi karte.">Notes stay in this browser. To be understood, your words go through our server to Sarvam. We do not save them.</p></form>
<div id="careBox" tabindex="-1" hidden><p data-h="Aap akele nahi hain. Kisi apne se abhi baat kijiye.">You are not alone. Please talk to someone close to you now.</p><p>Tele-MANAS: <a href="tel:14416"><b>14416</b></a></p></div>
<div id="found"></div></div></section>
<section class="band sun" id="mine" hidden><div class="in"><h2 data-h="Aapka pattern">Your pattern</h2><ul id="tally"></ul><div id="list"></div>
<div class="row" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:24px"><button class="plain" id="out" type="button" data-h="Notes download kijiye">Download my notes</button><button class="plain" id="wipe" type="button" data-h="Sab mita dijiye">Delete all notes</button></div></div></section></main>''','<script src="/static/ears.js"></script><script src="/static/notes.js"></script>')
page("community","Tell us what did not work | Apna Circuit","Try Apna Circuit and tell us what confused you. See what others said, and what we changed.","/community",'''<main>
<section class="band"><div class="in"><h1 data-h="Kya theek nahi laga?">Tell us what did not work</h1>
<p class="lead" data-h="Pehle app try kijiye. Phir sach bataiye. Sign in ki zaroorat nahi.">Try the app first. Then be honest with us. You do not need to sign in.</p>
<form class="write" id="form" onsubmit="return false">
<fieldset class="ask1"><legend data-h="Kya samajh aaya ki yeh app kis liye hai?">Did you understand what this app is for?</legend><div><label><input type="radio" name="clear" value="yes" required><span data-h="Haan">Yes</span></label><label><input type="radio" name="clear" value="partly" required><span data-h="Thoda">A little</span></label><label><input type="radio" name="clear" value="no" required><span data-h="Nahi">No</span></label></div></fieldset><fieldset class="ask1"><legend data-h="Kya aap trading karte hain?">Do you trade?</legend><div><label><input type="radio" name="trades" value="options" required><span data-h="Haan, options">Yes, options</span></label><label><input type="radio" name="trades" value="other" required><span data-h="Haan, kuch aur">Yes, other things</span></label><label><input type="radio" name="trades" value="no" required><span data-h="Nahi">No</span></label></div></fieldset>
<label class="line" for="trouble" data-h="Kya samajh nahi aaya, ya kaam nahi kiya?">What confused you, or did not work?</label><textarea id="trouble" minlength="3" maxlength="1000" required></textarea>
<label class="line" for="wish" data-h="Sabse pehle kya theek karein? (zaroori nahi)">What should we fix first? (optional)</label><textarea id="wish" class="short" maxlength="500"></textarea>
<label class="line" for="name" data-h="Aapka naam (zaroori nahi)">Your name (optional)</label><input id="name" maxlength="40" autocomplete="given-name">
<label class="keep"><input type="checkbox" id="may"><span data-h="Yeh is page par dikha sakte hain">You may show this on this page</span></label>
<p class="src" data-h="Phone number, account number ya OTP mat likhiye. Tick nahi karenge, toh sirf app banane wala padhega.">Please do not write phone numbers, account numbers or an OTP. If you do not tick this, only the maker of the app reads it.</p>
<div class="row"><button class="go" id="send" data-h="Bhejiye">Send</button></div><p id="say" role="status"></p></form></div></section>
<section class="band sun" id="told"><div class="in"><h2 data-h="Logon ne kya kaha">What people told us</h2>
<p class="lead" data-h="Jin logon ne ijaazat di, unki baat yahan hai, taareef ho ya shikayat.">From people who said we may show it, praise or complaint.</p><ul class="signs" id="wall"></ul><p id="none" data-h="Abhi yahan kuch nahi hai. Pehli baat aap keh sakte hain.">Nothing here yet. Yours could be the first.</p></div></section></main>''','<script src="/static/community.js"></script>')

page("limit","What would your limit have kept? | Apna Circuit","Say or upload past trades, and see how many rupees came after your own loss limit. Free. No tips.","/limit",f'''<main>
<section class="band"><div class="in"><h1 data-h="Aapki limit kitna bachati?">What would your limit have kept?</h1>
<p class="lead" data-h="Kisi ek din ke trade kram se bataiye, kisi bhi Bharatiya bhasha mein. Hum dikhayenge ki aapki limit ke baad kitna gaya, ya aaya.">Tell us one day’s trades in order, in any Indian language. We show how much was lost, or won, after your own limit.</p>
<form class="write" id="form" onsubmit="return false"><textarea id="text" class="short" maxlength="500" aria-label="Your trades, in order" data-ph="600 gaya, phir 900 ka fayda, phir 1,200 gaya, phir 2,500 gaya"></textarea>
<div class="row"><button class="go" id="go" data-h="Hisaab dikhaiye">Work it out</button><button class="plain" type="button" id="mic" data-h="Bol kar bataiye">Say them</button><button class="plain" type="button" id="pickfile" data-h="Tradebook file daaliye">Use a tradebook file</button><input type="file" id="file" accept=".csv,text/csv" hidden></div>
<p class="src" data-h="File: Zerodha Console ki tradebook CSV. Sirf symbol, buy ya sell, quantity, daam aur samay hamare server par hisaab ke liye jaate hain. Hum unhe rakhte nahi, aur file Sarvam ko nahi jaati. Boli ya likhi baat Sarvam ko jaati hai.">File: the tradebook CSV from Zerodha Console. Only the symbol, buy or sell, quantity, price and time go to our server for the sum. We do not keep them, and the file does not go to Sarvam. What you say or type goes to Sarvam.</p>
<p id="say" role="status"></p></form>
<div id="careBox" tabindex="-1" hidden><p data-h="Aap akele nahi hain. Kisi apne se abhi baat kijiye.">You are not alone. Please talk to someone close to you now.</p><p>Tele-MANAS: <a href="tel:14416"><b>14416</b></a></p></div>
<span id="own" hidden></span><div class="keptbox" id="kept" data-sample="{SAMPLE}"></div><p class="sr" id="sayKept" role="status"></p></div></section></main>''','<script src="/static/ears.js"></script><script src="/static/limit.js"></script>')
