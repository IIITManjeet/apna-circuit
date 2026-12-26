"""Writes the landing, lesson and notes pages:  python tools/pages.py"""
from pathlib import Path
R=Path(__file__).resolve().parent.parent/"apna_circuit"
def page(name,title,desc,cur,body,scripts):
    nav="".join(f'<a href="{u}"{" aria-current=page" if u==cur else ""} data-h="{h}">{e}</a>' for u,e,h in (("/learn","Learn","Seekhiye"),("/notes","Mistakes","Galtiyan"),("/#news","News","News"),("/app","Practise","Practice")))
    (R/f"{name}.html").write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://apna-circuit-tau.vercel.app/static/share.jpg">
<link rel="stylesheet" href="/static/type.css"><link rel="stylesheet" href="/static/site.css">
</head>
<body>
<div class="top"><div class="in"><a class="brand" href="/">Apna Circuit</a><nav aria-label="Main">{nav}</nav><button id="tongue" type="button">Hinglish</button></div></div>
{body}
<footer><div class="in"><p data-h="Yeh sikhane ke liye hai, investment advice nahi. Hum koi tip, call ya market ka andaza nahi dete.">This is for learning. It is not investment advice, and we give no tips, calls or market views.</p>
<p data-h="Practice market mein pretend paisa hai. Koi asli broker juda nahi hai. Humne abhi yeh saabit nahi kiya ki isse aadat badalti hai.">The practice market uses pretend money and no real broker is connected. We have not yet shown that it changes habits.</p>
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
 "Some brokers can close your positions when the day’s loss reaches a number you set. Dhan, FYERS and Upstox offer versions of this. The exit is at the market price, so the final loss can be larger.",
 "Kuch broker din ka loss aapki limit par pahunchte hi position band kar sakte hain. Dhan, FYERS aur Upstox mein aisa feature hai. Exit market price par hota hai, isliye aakhri loss zyada ho sakta hai.",
 [("Comparison of brokers, October 2026","https://onetradejournal.com/brokers/kill-switch-comparison")]),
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
 "Buying one option and selling another can cap the loss before you enter. It caps the gain too.",
 "Ek option khareed kar doosra bechne se loss pehle se seemit ho sakta hai. Fayda bhi seemit hota hai.",
 [("Lesson: strategies that cap the loss","/learn#spread")]),
("Help when a loss feels too heavy","Jab loss ka bojh zyada lage",
 "Tele-MANAS is the government’s free mental health helpline. Call 14416 at any hour.",
 "Tele-MANAS sarkar ki free mental health helpline hai. Kabhi bhi 14416 par call kijiye.",
 [("Call 14416","tel:14416")]),
]
def ex(e,h,pe,ph,links):
    ls=", ".join(f'<a href="{u}"{"" if u[0] in "/t" else " target=_blank rel=noopener"}>{n}</a>' for n,u in links)
    return f'<details><summary><b data-h="{h}">{e}</b></summary><p data-h="{ph}">{pe}</p><p class="src">{ls}</p></details>'
home=f'''<main>
<section class="hero"><div class="in">
<div><h1 data-h="Samajh aaye, tabhi trade.">Trade only if you understand the trade.</h1>
<p class="lead" data-h="Yeh ticket tab tak BUY nahi karega jab tak aap teen baatein nahi samajhte. Koshish kijiye.">This ticket will not let you buy until you know three things. Try it.</p>
<div class="scene"><canvas id="world" role="img" aria-label="Bablu, a trader. He calms down as you answer."></canvas></div></div>
<div class="ticket" id="ticket"></div>
</div></section>

<section class="band" id="story"><div class="in"><h2 data-h="Bablu ka ek din">One day with Bablu</h2><ol class="tale"><li><img src="/static/morning.webp" width="900" height="900" loading="lazy" alt=""><b data-h="Subah, dimaag shaant hai.">In the morning, he is calm.</b><span data-h="“Do loss, phir main rukunga.”">“Two losses, and I stop.”</span></li><li><img src="/static/tempt.webp" width="900" height="900" loading="lazy" alt=""><b data-h="Gyarah baje, Lalach aata hai.">By eleven, greed arrives.</b><span data-h="“Bas ek aur.”">“Just one more.”</span></li><li><img src="/static/call.webp" width="900" height="900" loading="lazy" alt=""><b data-h="Tab phone bajta hai.">Then the phone rings.</b><span data-h="Subah wala Bablu bol raha hai.">It is Bablu, from this morning.</span></li><li><img src="/static/night.webp" width="900" height="900" loading="lazy" alt=""><b data-h="Aaj ke liye band.">Closed for today.</b><span data-h="Lalach pinjre mein, chai garam.">Greed is locked up. The chai is hot.</span></li></ol><p style="margin-top:44px"><a class="go" href="/app" data-h="Apna din shuru kijiye">Start your practice day</a></p></div></section>

<section class="band green"><div class="in"><h2 data-h="FY26 mein har 100 mein se kareeb 88 traders ka loss hua">In FY26, about 88 of every 100 traders lost money</h2>
<div class="hundred" id="hundred" role="img" aria-label="100 candles: 88 falling, 12 rising"></div>
<p class="lead" data-h="Yeh SEBI ki study hai, equity futures aur options mein individual traders par: 87.7% ka net loss, charges ke baad. Average net loss kareeb ₹1.17 lakh.">This is SEBI’s study of individual traders in equity futures and options: 87.7% had a net loss after costs. The average net loss was about ₹1.17 lakh.</p>
<p class="src" style="margin-top:14px"><a href="https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf" target="_blank" rel="noopener">SEBI, August 2026</a></p></div></section>

<section class="band sun" id="exist"><div class="in"><h2 data-h="Yeh sab hota hai, par bahut logon ko pata nahi">These exist, and many traders never hear of them</h2>
<div class="exist">{"".join(ex(*x) for x in exist)}</div></div></section>

<section class="band" id="library"><div class="in"><h2 data-h="Ek ek sawaal se samjhiye">Learn it one question at a time</h2>
<p class="lead" data-h="{{n}} chhote lesson. Har ek mein ek tasveer aur ek sawaal.">13 short lessons. Each has a picture you can read at a glance, and one question.</p>
<ul class="wall" id="wall"></ul></div></section>

<section class="band green"><div class="in two"><div><h2 data-h="Aapki galtiyan, yaad rakhi hui">Your mistakes, remembered</h2>
<p class="lead" data-h="Bol kar ya likh kar bataiye kya galat hua, apni bhasha mein. Notes ka matlab milaya jaata hai, sirf shabd nahi. Wahi galti alag shabdon mein ho, tab bhi dikhegi.">Say or type what went wrong, in your own language. Notes are matched by meaning, not only by words, so the same mistake shows up even when you describe it differently.</p>
<p class="lead" data-h="Notes aapke browser mein rehti hain.">Your notes stay in your browser.</p><a class="go" style="background:var(--sun);color:var(--ink)" href="/notes" data-h="Pehli note likhiye">Write your first note</a></div>
<div aria-hidden="true"><div class="memo"><small data-h="Misaal, aaj">Example, today</small>“2 loss ke baad gussa aa gaya, double lot le liya.”</div><div class="memo old"><small data-h="Misaal, 9 din pehle. Milti-julti galti">Example, 9 days ago. Similar mistake</small>“Wanted my money back, so I went bigger.”</div></div></div></section>

<section class="band" id="news"><div class="in"><h2 data-h="SEBI aur RBI se taaza">Latest from SEBI and RBI</h2>
<p class="lead" data-h="Headlines seedhe unki apni site se. Hum koi raay nahi jodte.">Headlines straight from their own sites. We add no opinion.</p><ul class="news" id="feed"><li data-h="Headlines aa rahi hain">Getting headlines</li></ul></div></section>
</main>'''.replace("{n}","13")
page("home","Apna Circuit: trade only if you understand the trade","Learn options one question at a time, promise your limit in your own voice, and remember your mistakes. In Indian languages, with Sarvam AI.","/",home,'<script src="/static/figures.js"></script><script src="/static/bablu.js"></script><script src="/static/home.js"></script>')
page("learn","Learn options, one question at a time | Apna Circuit","13 short lessons on options, risk, charges and scams for Indian traders. No tips.","/learn",'<main class="in learn"><nav class="steps" id="steps" aria-label="Lessons"></nav><article class="lesson" id="lesson"></article></main>','<script src="/static/figures.js"></script><script src="/static/learn.js"></script>')
page("notes","My trading mistakes, matched by meaning | Apna Circuit","Write what went wrong in any Indian language and see similar mistakes from before.","/notes",'''<main>
<section class="band" id="new"><div class="in"><h1 data-h="Aaj kya galat hua?">What went wrong today?</h1>
<form class="write" id="form"><textarea id="text" maxlength="500" aria-label="What went wrong" data-ph="2 loss ke baad gussa aa gaya, double lot le liya"></textarea>
<div class="row"><button class="go" id="save" data-h="Note rakhiye">Keep this note</button><button class="plain" type="button" id="mic" data-h="Bol kar bataiye">Say it instead</button><button class="plain" type="button" id="find" data-h="Kya pehle bhi hua hai?">Has this happened before?</button></div>
<p id="say" role="status"></p>
<p class="src" data-h="Notes isi browser mein rehti hain. Samajhne ke liye text ya awaaz hamare server se Sarvam ko jaati hai, hum save nahi karte.">Notes stay in this browser. To be understood, your words go through our server to Sarvam. We do not save them.</p></form>
<div id="careBox" hidden><p data-h="Aap akele nahi hain. Kisi apne se abhi baat kijiye.">You are not alone. Please talk to someone close to you now.</p><p>Tele-MANAS: <a href="tel:14416"><b>14416</b></a></p></div>
<div id="found" aria-live="polite"></div></div></section>
<section class="band sun" id="mine" hidden><div class="in"><h2 data-h="Aapka pattern">Your pattern</h2><ul id="tally"></ul><div id="list"></div>
<div class="row" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:24px"><button class="plain" id="out" type="button" data-h="Notes download kijiye">Download my notes</button><button class="plain" id="wipe" type="button" data-h="Sab mita dijiye">Delete all notes</button></div></div></section></main>''','<script src="/static/notes.js"></script>')
