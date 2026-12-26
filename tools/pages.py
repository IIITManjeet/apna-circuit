"""Writes the landing, lesson and notes pages:  python tools/pages.py

English is in the page. Hinglish is in data-h and swapped in by site.js.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "apna_circuit"
RING = '<svg viewBox="0 0 26 26" aria-hidden="true"><path d="M13 3a10 10 0 1 1-6.4 2.3" fill="none" stroke="#10233a" stroke-width="4" stroke-linecap="round"/></svg>'
SITE = "https://apna-circuit-tau.vercel.app"


def page(name, title, about, here, body, scripts):
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == here else ""} data-h="{h}">{e}</a>' for u, e, h in (
        ("/learn", "Learn", "Seekhiye"), ("/app", "Practise", "Practice"), ("/notes", "Mistakes", "Galtiyan"), ("/#news", "News", "News")))
    scripts = "".join(f'<script src="/static/{s}.js"></script>' for s in ("site", *scripts))
    (OUT / f"{name}.html").write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><meta name="description" content="{about}"><meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{title}"><meta property="og:description" content="{about}"><meta property="og:image" content="{SITE}/static/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/static/mona-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/static/type.css"><link rel="stylesheet" href="/static/site.css">
</head>
<body>
<header class="top"><div class="in"><a class="brand" href="/">{RING}Apna Circuit</a><nav aria-label="Main">{nav}</nav><button id="tongue" type="button">Hinglish</button></div></header>
{body}
<footer><div class="in"><p data-h="Sikhane ke liye. Investment advice nahi, koi tip nahi. Practice market mein pretend paisa hai aur koi asli broker juda nahi. Humne abhi yeh saabit nahi kiya ki isse aadat badalti hai.">For learning. Not investment advice, and no tips. The practice market uses pretend money and no real broker is connected. We have not yet shown that it changes habits.</p><p><a href="https://github.com/IIITManjeet/apna-circuit">GitHub</a></p></div></footer>
{scripts}
</body>
</html>
''', encoding="utf-8")


EXIST = [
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


def item(e, h, more, more_h, links):
    links = ", ".join(f'<a href="{u}"{"" if u[0] in "/t" else " target=_blank rel=noopener"}>{n}</a>' for n, u in links)
    return f'<details><summary><span data-h="{h}">{e}</span></summary><p data-h="{more_h}">{more}</p><p class="src">{links}</p></details>'


page("home", "Apna Circuit. Trade only if you understand the trade", "See what an option can do to your money before you buy it. Learn, practise, and stop at your own limit, in your own voice.", "/", f'''<main>
<section class="hero"><canvas id="solid" role="img" aria-label="A solid shape of one bought option. Low and pink is loss, high and blue-green is gain. It sinks as days pass."></canvas><span class="tag" id="now" data-h="Aaj">Today</span><span class="tag" id="end" data-h="Aakhri din">Last day</span>
<div class="in"><div><h1 data-h="Samajh aaye, tabhi trade.">Trade only if you understand the trade.</h1><div class="acts"><a class="go" href="/app" data-h="Practice kijiye">Practise free</a><a class="quiet" href="/learn" data-h="Seekhiye">Learn</a></div></div>
<div class="read"><div><small id="when"></small><output id="money"></output></div><label class="src"><span data-h="Din beetne dijiye">Let the days pass</span><input type="range" id="days" min="0" max="7" step="0.05" value="7" style="direction:rtl"></label></div></div></section>

<section class="tale" aria-label="Bablu's day">
<figure class="sun2"><img src="/static/morning.webp" width="1200" height="960" loading="lazy" alt="Bablu in the morning with a clay cup of chai, the sun behind him"><figcaption><b data-h="Subah, Bablu ka dimaag shaant hai.">In the morning, Bablu is calm.</b><span data-h="“Do loss, phir main rukunga.”">“Two losses, and I stop.”</span></figcaption></figure>
<figure class="dusk"><img src="/static/tempt.webp" width="1200" height="960" loading="lazy" alt="Lalach, a purple horned figure, holds Bablu's shoulders as prices fall"><figcaption><b data-h="Gyarah baje, Lalach aata hai.">By eleven, Lalach arrives.</b><span data-h="“Bas ek aur.”">Greed whispers, “Just one more.”</span></figcaption></figure>
<figure class="rani"><img src="/static/call.webp" width="1200" height="960" loading="lazy" alt="Two Bablus on the phone, one calm and one worried"><figcaption><b data-h="Tab phone bajta hai.">Then the phone rings.</b><span data-h="Subah wala Bablu bol raha hai.">It is Bablu, from this morning.</span></figcaption></figure>
<figure class="deep"><img src="/static/night.webp" width="1200" height="960" loading="lazy" alt="Bablu rests with his chai, and Lalach is in a cage"><figcaption><b data-h="Aaj ke liye band.">Closed for today.</b><span data-h="Lalach pinjre mein, chai haath mein.">Lalach is locked up. The chai is still hot.</span></figcaption></figure></section>

<section class="band"><div class="in split"><img class="pic big-pic" src="/static/pearls.webp" width="1080" height="1080" loading="lazy" alt="100 beads in a tray: 88 pink for a loss, 12 pale for a gain">
<div><h2 data-h="100 mein se 88 ka loss.">88 of 100 lost money.</h2><p class="lead" data-h="Equity futures aur options mein individual traders, FY26, charges ke baad.">Individual traders in equity futures and options, FY26, after costs.</p><p class="src" style="margin-top:18px"><a href="https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf" target="_blank" rel="noopener" data-h="SEBI study, August 2026: 87.7%">SEBI study, August 2026: 87.7%</a></p></div></div></section>

<section class="band" style="background:#f7cfda"><div class="in split flip"><div><img class="pic big-pic" id="voice" src="/static/voice.webp" width="1080" height="1080" loading="lazy" alt="A real voice recording as a ring of bars around a nearly closed circuit"></div>
<div><h2 data-h="Limit par, aapki apni awaaz call karti hai.">At your limit, your own voice calls you.</h2><p class="lead" data-h="Subah vaada boliye. Limit lagte hi wahi awaaz bajti hai, phir din band.">Say your promise in the morning. When you hit your limit, you hear it back, and the day locks.</p><div class="acts"><button class="go" id="hear" type="button" data-h="Ek vaada suniye">Hear a promise</button><a class="quiet" href="/app" data-h="Apna boliye">Say yours</a></div><p class="src" style="margin-top:20px" data-h="Yeh namoona AI awaaz hai, Sarvam Bulbul se.">This sample is an AI voice, made with Sarvam Bulbul.</p></div></div></section>

<section class="band sun"><div class="in split flip"><div><svg class="map" id="map" viewBox="-60 -40 720 520" role="img" aria-label="23 sample notes. Notes about the same mistake sit together."></svg></div>
<div><h2 data-h="Ek hi galti, alag shabd.">Same mistake, different words.</h2><p class="lead" data-h="Har bindu ek namoona note hai, 7 bhashaon mein. Ek jaisi galtiyan paas aati hain. Kisi par tap kijiye.">Each dot is a sample note, in one of 7 languages. The same mistakes gather together. Tap one.</p><div id="quote" aria-live="polite"></div><div class="acts"><a class="go" href="/notes" data-h="Apni note likhiye">Write yours</a></div></div></div></section>

<section class="band"><div class="in"><h2 data-h="Dekh kar samjhiye.">Learn it by looking.</h2><ul class="wall" id="wall"></ul></div></section>

<section class="band" id="exist" style="background:#cbe4e8"><div class="in"><h2 data-h="Kya aapko pata tha ki yeh hai?">Did you know these exist?</h2><div class="exist">{"".join(item(*x) for x in EXIST)}</div></div></section>

<section class="band" id="news"><div class="in"><h2 data-h="SEBI aur RBI se.">From SEBI and RBI.</h2><ul class="news" id="feed"><li class="src" data-h="Headlines aa rahi hain">Getting headlines</li></ul></div></section>
</main>''', ("surface", "library", "figures", "map", "home"))
page("learn", "Learn options by looking | Apna Circuit", "13 short lessons with pictures you can move: options, risk, charges and scams, for Indian traders. No tips.", "/learn",
     '<main class="in learn"><nav class="steps" id="steps" aria-label="Lessons"></nav><div class="cover" id="cover"></div><article class="lesson" id="lesson"></article></main>', ("surface", "library", "figures", "learn"))
page("notes", "Mistakes, remembered | Apna Circuit", "Say what went wrong in any Indian language and see when it happened before.", "/notes", '''<main>
<section class="note" id="new"><div class="in"><h1 data-h="Aaj kya galat hua?">What went wrong today?</h1>
<form class="write" id="form"><textarea id="text" maxlength="500" aria-label="What went wrong" data-ph="2 loss ke baad gussa aa gaya, double lot le liya"></textarea>
<div class="acts"><button class="go" id="save" data-h="Note rakhiye">Keep this note</button><button class="quiet" type="button" id="mic" data-h="Bol kar bataiye">Say it instead</button><button class="quiet" type="button" id="find" data-h="Kya pehle bhi hua hai?">Has this happened before?</button></div>
<p id="say" role="status"></p><p class="src" data-h="Notes isi browser mein rehti hain. Samajhne ke liye hamare server se Sarvam ko jaati hain, hum save nahi karte.">Notes stay in this browser. They pass through our server to Sarvam to be understood, and we do not save them.</p></form>
<div id="careBox" hidden><p data-h="Aap akele nahi hain. Kisi apne se abhi baat kijiye.">You are not alone. Please talk to someone close to you now.</p><p>Tele-MANAS: <a href="tel:14416"><b>14416</b></a></p></div><div id="found" aria-live="polite"></div></div></section>
<section class="note mist" id="mine" hidden><div class="in"><h2 data-h="Aapka pattern">Your pattern</h2><ul id="tally"></ul><div id="list"></div><div class="acts" style="margin-top:36px"><button class="quiet" id="out" type="button" data-h="Notes download kijiye">Download my notes</button><button class="quiet" id="wipe" type="button" data-h="Sab mita dijiye">Delete all notes</button></div></div></section></main>''', ("library", "notes"))
