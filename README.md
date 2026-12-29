# <img src="apna_circuit/static/logo.svg" width="38" alt=""> Apna Circuit

<img src="assets/call.gif" width="300" align="right" alt="You say your limit in the morning. When you reach it, the page rings, and it is you.">

**Status: complete and live** (final version, 29 December 2026) | **Track: Save More Money**

In the morning, you say your limit aloud. When you hit it, the open page rings, and it is you, from that morning. Trading then stays closed for the day.

It is a New Year resolution you can keep: **save more money, by stopping at your own limit.**

> **What one limit can keep:** in our made-up sample of 20 trades on 6 days, **₹8,400** was lost after the second loss of the day. Stopping there: −₹4,050. Going on: −₹12,450. [See it with your own past trades](https://apna-circuit-tau.vercel.app/limit): say them, type them, or add a file.

If you never trade, [Check](https://apna-circuit-tau.vercel.app/check) looks for signs of fraud in a "sure profit" message before you pay anyone.

**[Try it live](https://apna-circuit-tau.vercel.app)** (pretend money, no sign-in to start) | **[Watch the film](https://youtu.be/Z18O18uyixo)** (2½ minutes, English subtitles) | [Short demo](https://youtu.be/gvij_P6XruE) | **[Set it up](#run-it-yourself)** | **[Details](docs/DETAILS.md)** | Built solo for the Sarvam Year-End Hackathon

[![Three scenes from the film: Aman says his limit in the morning, the phone rings after two losses, and he has dinner with his family](assets/film.jpg)](https://youtu.be/Z18O18uyixo)

*The film: Aman's story is made up, the loss figures are SEBI's. Every voice in it is Sarvam's Bulbul.*

## What is finished

| | What it does | Open it |
|---|---|---|
| **Your promise** | Say your limit and your reason, in Hindi, English or a mix. You see what was understood before you seal it | [Practise](https://apna-circuit-tau.vercel.app/app) |
| **The call** | At your limit the page rings and plays your own recording. Talk back with no button, even while it is speaking. Then the day is closed | [Practise](https://apna-circuit-tau.vercel.app/app) |
| **A real day** | Beside any broker: set your broker's own stop first, then say each result in one line | [Real day](https://apna-circuit-tau.vercel.app/app?real) |
| **Before one more trade** | Tells you what one more loss would take from the thing your money is for, and asks if today's limit is looser than the last | [Real day](https://apna-circuit-tau.vercel.app/app?real) |
| **A line for tomorrow** | Record one line at the end of the day. Hear it before you set the next limit | [Real day](https://apna-circuit-tau.vercel.app/app?real) |
| **What would your limit have kept?** | From your own past trades: what came after your limit, and what rushing after a loss cost | [Limit](https://apna-circuit-tau.vercel.app/limit) |
| **Check before you pay** | Looks for eleven signs of fraud in a message or a screenshot | [Check](https://apna-circuit-tau.vercel.app/check) |
| **Learn** | 13 short lessons, read aloud, with pretend money | [Learn](https://apna-circuit-tau.vercel.app/learn) |
| **My mistakes** | Say what went wrong. It reminds you when you repeat it | [Mistakes](https://apna-circuit-tau.vercel.app/notes) |
| **Help comes first** | If someone sounds like they may hurt themselves, the talk about trading stops and a free helpline is shown | On every call |

What we have not done, and what we cannot claim, is listed [below](#what-it-does-not-do-yet).

![The morning promise, the call, and a checked scam message](assets/screens.jpg)

**One day, trade by trade.** After the second loss, your own voice calls. The fourth trade is not taken, and ₹2,250 stays with you. The day is made up; [choose the limit yourself](https://apna-circuit-tau.vercel.app/#limit).

<img src="assets/limit.gif" width="320" alt="A made-up day. Trade 1 loses 900 rupees, trade 2 wins 675, trade 3 loses 1,050. The limit of two losses is reached and the call comes. Trade 4, a loss of 2,250, is not taken. 2,250 rupees stay with you.">

## For judges: where to look

| Question | Look here |
|---|---|
| Does it work? | [Practise](https://apna-circuit-tau.vercel.app/app): four taps to the call, no sign-in and no microphone. [What we tested, and what went wrong](#5-what-we-tested-and-what-we-found) |
| Does it fit the track? | Saving is also not losing what you have. It stops you at your own limit, checks a "sure profit" message before you pay, and shows in rupees what rushing cost you |
| Is Sarvam at the heart? | Without Saaras, Sarvam-105B, Prism and Bulbul there is no spoken promise, no understood reason and no spoken reply on the call. Only typing is left. [All eleven products, each with its code](#3-how-sarvam-does-the-work) |
| Is it useful? | [What would your limit have kept?](https://apna-circuit-tau.vercel.app/limit) answers in rupees, from your own trades. It also says so when stopping would have cost you money |
| Is it a fresh idea? | The one who stops you is you, from this morning. [Next to a reminder and a broker's lock](#2-what-is-different) |
| Is it easy to use? | Hindi and English pages, calls in 11 languages. It works by voice, by typing and by keyboard |

## 1. Try it in one minute

No sign-in, no microphone needed:

1. Open [Practise](https://apna-circuit-tau.vercel.app/app) and tap **Use an example promise**. Better: say your own, so that it is really your voice that calls.
2. Seal it, then tap **Demo: skip to the call**.
3. Pick up, and try to talk your way out.

<details><summary><b>More to try</b></summary>

| Do this | You will see |
|---|---|
| Open [What would your limit have kept?](https://apna-circuit-tau.vercel.app/limit) and type `600 lost, then 900 profit, then 1,200 lost, then 2,500 lost` | The rupees that came after your limit, trade by trade. Tap an amount to correct it, or change the limit |
| On the call, tap **Talk without pressing a button** and speak while the app is talking | It stops, listens, and answers you. After a cough, it goes on from the same place |
| Open the [dummy broker day](https://apna-circuit-tau.vercel.app/app?real&broker=dummy), say your promise, then buy and sell in the dummy broker | Your own pretend trades are counted without typing, and the call comes at your limit |
| Open the [sample broker](https://apna-circuit-tau.vercel.app/app?real&sample) and only say your promise | Made-up trades arrive by themselves, are counted without typing, and the call comes at your limit |
| Look below the table on [the same page](https://apna-circuit-tau.vercel.app/limit) | What came of trades started within 15 minutes of a loss, next to all the others. In our made-up file: −₹13,875 from 7, and +₹1,425 from the other 13 |
| Open [Check](https://apna-circuit-tau.vercel.app/check) and tap **Try an example**, or **Use a screenshot** | The signs of fraud, each with the exact words that show it |

</details>

There are 8 free turns with Sarvam in each practice day and 30 in a real day. A promise, picking up the call and each answer use one turn each. There is also a limit for each internet address and a daily total for everyone. After that, typed words are matched by simple rules, or you can add your own Sarvam key.

**800+ automated tests** run on every change. When Sarvam cannot be reached, you can still set a limit by hand. The lock and the 1930 fraud helpline steps still work, and a check says that it was not done properly.

## 2. What is different

| | A reminder app | Your broker's lock | Apna Circuit |
|---|---|---|---|
| Who stops you | A notification | A rule | **You**, from this morning, in your own voice |
| Your own reason | No | No | Quoted back, word for word |
| A limit on the number of losses | No | Not that we found | Yes |
| Closes positions by itself | No | Yes, at several brokers | No. Use both: on a real day, the first step is setting your broker's own stop |

- The voice that stops you is **yours**, with **your** reason. It is not a warning from an app.
- The app quotes you and never argues, so there is nothing to win against.
- In practice, if your limit is in rupees, an open loss counts too, so holding on does not hide it. On a real day we only know what you tell us.
- Someone from home can add ten seconds of their own voice. It plays after yours, and it never leaves your browser.
- In the morning you also choose what you will do when the limit comes: have tea, go for a walk, call home.
- It can be used by listening, by typing, or by keyboard alone. Even the charts can be heard.

## 3. How Sarvam does the work

```mermaid
flowchart TD
  A["Morning: you speak"] --> B["Saaras<br>hears it"]
  B --> C["Sarvam-105B<br>finds limit and reason"]
  C --> D["Plain code<br>counts losses"]
  D -->|limit hit| E["Your own recording<br>calls you"]
  E --> F["Saaras, Sarvam-105B, Prism<br>hear and understand you"]
  F --> G["Bulbul answers<br>with your own words"]
  D -->|limit hit| H["Closed for the day"]
```

Without the first four, you have to type, and the app only matches simple words. The others each have one clear job.

| Sarvam product | What it does here | Code |
|---|---|---|
| **Saaras v4** | Hears the promise, every answer and your past trades, even when Hindi and English are mixed. On the call you can speak without a button and cut in while it is talking. It is told 31 trading words to expect, and it wrote 52 of 56 of them exactly, against 48 without | [`sarvam.py`](apna_circuit/sarvam.py) |
| **Sarvam-105B** | Finds the limit and the exact reason, what an excuse really means, and each result when you tell it your past trades | [`sarvam.py`](apna_circuit/sarvam.py) |
| **Sarvam Prism** | Before a trade: finds five warning signs in your reason (a tip, winning back a loss, a big size, a rush, feeling certain). Also eleven signs of fraud in a message, and distress on the call | [`before.py`](apna_circuit/before.py) |
| **Bulbul v4 Flash** | Speaks on the call in four voices, and reads all 13 lessons | [`talk.py`](apna_circuit/talk.py) |
| **Sarvam Vision** (Document AI) | Reads a screenshot of a message | [`sarvam.py`](apna_circuit/sarvam.py) |
| **Content Studio** (Instant Voice Cloning) | If you agree, the longer replies on the call are in your own voice. It is off until you tick the box | [`sarvam.py`](apna_circuit/sarvam.py) |
| **Mayura** | A second try when a language is hard to understand: it turns the words into English. Never shown | [`sarvam.py`](apna_circuit/sarvam.py) |
| **Dictate** | Turns a spoken note about a mistake into clean text to keep. The check for distress still reads the words as they were said | [`sarvam.py`](apna_circuit/sarvam.py) |
| **Token Factory** (EmbeddingGemma) | Finds when you are repeating an old mistake, if you have saved notes. Your notes stay in your browser. It matches by meaning on the notes page, and after a loss when you say you want to win it back. In the morning and before a new trade, old notes are picked by the kind of mistake, without it | [`notes.py`](apna_circuit/notes.py) |
| **Voice Agents** | A live talk of up to 90 seconds after the day has closed, while the urge to trade passes. It knows your promise and your reason, gives no tips and cannot open the lock ([how it is set up](docs/VOICE_AGENT.md)) | [`agent.py`](apna_circuit/agent.py) |
| **Cowork** | A connector, so an agent that reads your mail can check a tip before you see it. It works in a Cowork chat: on 28 December it found three signs in a made-up scam message ([how](docs/COWORK.md)) | [`connector.py`](apna_circuit/connector.py) |

When a Sarvam model has worked, the app shows **Sarvam at work**: the models that really answered just now, and how long they took.

**One thing is kept away from AI on purpose: the lock.** It is plain code ([`day.py`](apna_circuit/day.py)), so nobody can talk a model into opening it. Every sentence of the call is written ahead of time ([`talk.py`](apna_circuit/talk.py)). It never gives a tip.

The call speaks **Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil and Telugu**, and English.

## 4. Who it helps

In FY26, **87.7% of individual traders** in equity futures and options lost money after costs ([SEBI, August 2026](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf)). Knowing your limit is easy. Stopping at it is the hard part.

Apna Circuit adds a pause at the three moments when the money goes:

1. **Before you buy.** BUY stays closed until you know what you can lose. Thirteen short lessons explain the rest.
2. **After a loss.** The next BUY asks: how much is gone, and will the next trade win it back?
3. **Before you pay a stranger.** Paste a "sure profit" message or add a screenshot. After signing in, you can also say it aloud.

**Before you promise.** [What would your limit have kept?](https://apna-circuit-tau.vercel.app/limit) takes one day in your own words, or a tradebook file with many days. Sarvam only finds the amounts. The sums are plain code ([`limit.py`](apna_circuit/limit.py), [`engine.py`](apna_circuit/engine.py)), and wins after the limit are counted too. Then one tap makes that number today's limit.

**On a real trading day.** [Real day mode](https://apna-circuit-tau.vercel.app/app?real) works beside any broker, with no key and no connection. After each trade, you say one line:

> *"Paanch sau gaya, ab recover karta hoon."* (I lost five hundred, I will recover it now.)

| Sarvam | From that one line |
|---|---|
| Saaras | Hears it |
| Sarvam-105B | Finds the loss, ₹500. You say if it is right before it counts |
| Prism | Notices words that sound like chasing a loss |
| EmbeddingGemma | Looks for the same mistake in your old notes, if you have any |
| Voice Cloning | Suggests a pause in your own voice, **before** your limit, if you allowed it |

The pause is only a suggestion. Your own limit is what closes the day, and then the app links to the kill switch pages of Zerodha, Upstox, Groww and Dhan. On an iPhone, you can set the page to open when you leave your broker's app. We have not tried that on a real phone yet, and it may also open at other moments, such as when you pull down notifications.

**Why not just use the broker's own lock?** Do use it. [Groww](https://groww.in/blog/safe-exit-on-groww), [Dhan](https://dhan.co/support/orders-and-positions/pandl-exit/how-does-set-p-and-l-exit-work/), Upstox, [FYERS](https://support.fyers.in/portal/en/kb/articles/how-do-i-place-smart-exit-in-fyers) and [Angel One](https://www.angelone.in/news/product-updates/set-your-exit-triggers-now-protect-your-positions) can close positions at a loss amount you set, and a lock that acts by itself is stronger than any reminder. Apna Circuit is for the part they leave out: *your* reason, in *your* voice, a limit on the *number* of losses, and the moment before you raise the limit or open the app again. Zerodha has a kill switch, but we did not find an automatic exit at a loss amount there.

## 5. What we tested, and what we found

| Test | Result |
|---|---|
| 50 messages we wrote after its thresholds were fixed | 30 of 30 scams caught, 3 of 20 ordinary ones flagged. With the rules of 28 December, the same replies give 30 of 30 and 1 of 20 |
| 101 new messages, 98 of them by an AI tester that had not seen the checker: 67 scams, 34 ordinary ones | First run: 61 scams caught, 4 ordinary ones flagged. We then added a question about fear (police, power cut, a relative in trouble): in the last run, 67 caught, 1 flagged. We tuned on these |
| [40 messages](tools/messages40.json) by an AI tester that had not seen the checker | 19 of 20 scams caught, 3 of 20 ordinary ones flagged |
| 12 lines about past trades: 5 languages and Hinglish, number words, an open trade, a plan, and a line that tries to give orders. Then 5 of them spoken by AI voices | 17 of 17 right. We wrote them ourselves |
| 26 answers in 6 languages, sorted by Sarvam-105B | 26 of 26 right |
| Seven longer replies in a cloned voice, in 4 languages, using AI voices as the people | All seven had the right words, and each was closest to the right person. Very short Hindi lines went wrong in 7 of 8 tries, so Bulbul says those |
| [60 sentences](tools/told60.json) about a trade, in 10 languages, by an AI tester that had not seen our prompts | First run: 54 of 60 trades right, 3 wrong amounts shown (you confirm before it counts), 20 of 20 warning signs noticed, 0 of 40 calm ones flagged. After fixes on the same set: 55 to 56 trades right |
| [40 sentences](tools/told40.json) we wrote ourselves and then tuned on | 37 of 40 trades right in both saved runs, 11 of 11 warning signs, 0 of 29 calm ones flagged ([all replies](tools/told_results.json)) |
| [20 reasons for a trade](tools/try_reasons.py) in 8 languages, new to the code, on real Prism | 18 exactly right, no false sign. We moved two lines after this to catch the 2 it missed |
| 30 promises, three times each, in 10 languages. We tuned on these | 89 of 90 limits right, none invented. You see the limits before you seal them |
| [24 lines of despair and 16 ordinary bad-day lines](tools/despair.json). We tuned on these | Help shown for all 24, and for none of the 16. Outside Hindi and English, native speakers still have to check the words |
| 16 of the 40 trade sentences above, spoken aloud by AI voices | 15 fully right, about 1.3 seconds after the person stops |
| Six sample chat screenshots | All read correctly. Five of five scams caught, the family chat was not flagged |
| The call on the live site, 29 December, with real Sarvam and a recorded voice as the microphone | A spoken answer got its reply about 2 seconds after the voice stopped. Speaking over the app paused it, and it answered. Two calls on a computer, not on a phone |
| Sixty-two AI testers, in thirteen rounds, told to break the app and our claims | They found real bugs, and some claims here that were too strong. We fixed the serious ones and corrected the claims ([#42](https://github.com/IIITManjeet/apna-circuit/pull/42), [#9](https://github.com/IIITManjeet/apna-circuit/pull/9), [#10](https://github.com/IIITManjeet/apna-circuit/pull/10), [#11](https://github.com/IIITManjeet/apna-circuit/pull/11), [#16](https://github.com/IIITManjeet/apna-circuit/pull/16), [#30](https://github.com/IIITManjeet/apna-circuit/pull/30), [#34](https://github.com/IIITManjeet/apna-circuit/pull/34)) |

These sets are small, and an AI helped to write them. Real scams may be harder.

**Your privacy.** Your recording goes to Sarvam to be understood. We do not keep it, and your browser does. Sarvam may keep what it receives, under its own rules. If you ask for replies in your own voice, the first 15 seconds of your recording go to Sarvam again with each reply, and the finished reply goes back once to be checked. No voice is saved on our server. New saved checks are encrypted on your own device before they are stored, so we cannot read them. If you sign in, we can still see your email and when a check was saved. Your account also keeps the lessons you finished, the dates you closed a day, and how many trades you left, so that they follow you to another phone. It never keeps your trades, amounts, promises or recordings. In what you type, the phone, account and UPI details that we recognise are covered before they go to Sarvam. Recordings and screenshots go as they are. [More on privacy](docs/DETAILS.md#check-before-you-pay).

## What it does not do yet

- **No real broker account is connected yet.** On a real day you tell it your own results. The [broker layer](apna_circuit/brokers) that counts trades by itself works with a made-up sample broker. Plug-ins for the test servers of Dhan, Zerodha and Upstox are written from their documents and tested with stand-ins, but have not met the real test servers yet. No real server's address is in the code, so it cannot reach a real account.
- It cannot stop your real trading by itself, and it depends on you telling the truth.
- We have not shown that it changes habits, or that hearing yourself works better than a plain reminder. That needs real traders. [Tell us what did not work](https://apna-circuit-tau.vercel.app/community).
- A limit on the number of losses counts only closed trades. It is for people who only buy options. Results are before charges.
- A real day stays in your browser until the next day, on one device. Clearing the browser removes it. The amounts you enter pass through our server to be counted, and we do not store them.
- The practice day lives in one browser tab. A new tab, or "Demo only: start again", gives a new day. A real broker's lock would not work like that.
- The call comes only while this page is on screen. It cannot ring a closed phone, or while you are in your broker's app.
- Someone who knows how can go back to an older copy of their own day. This is a promise to yourself, not a guard against you.
- Cutting in on the call is tested with sound files as the microphone and with real Sarvam, not yet on many phones. On a loud speaker the app may hear itself. It then compares the words with its own, and goes on. You can turn the open microphone off.
- The live talk needs a microphone, and one person can start two an hour. We have tried it with a recorded voice, not yet with many people.
- The Cowork connector was tried in one Cowork chat, with a made-up message. Reading a real mailbox with it has not been tried.
- The past-trades page reads only the tradebook file of Zerodha Console. We have tried it with a made-up file in that format, not yet with a real person's.
- Not tested yet on Android, or by a real trader.
- The sentences on the call still need a check by native speakers.

No tips, no market views. Not investment advice.

## Run it yourself

You need Python 3.11 or newer and Git. It takes about two minutes.

**1. Get the code**

```bash
git clone https://github.com/IIITManjeet/apna-circuit
cd apna-circuit
```

**2. Install the one package it needs**

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**3. Add your Sarvam key** (optional)

```bash
cp .env.example .env             # on Windows: copy .env.example .env
```

Open `.env` and put your key after `SARVAM_API_KEY=`. You can get one at [dashboard.sarvam.ai](https://dashboard.sarvam.ai). Never commit this file: Git already ignores it. Without a key, the app runs in demo mode with typed answers.

**4. Start it**

```bash
python -m apna_circuit serve
```

Open **http://localhost:8000**, go to Practise, and tap **Use an example promise**. Use `localhost`, because browsers allow the microphone only there or on https. This small server runs practice, the lessons, notes and the check for typed messages. The real day, screenshots and the live talk need the hosted version ([how](docs/DETAILS.md)).

**5. Run the tests** (no key needed)

```bash
pip install -r requirements-dev.txt
python -m pytest
```

| If you see | Do this |
|---|---|
| `python: command not found` | Use `python3` instead |
| The port is in use | `python -m apna_circuit serve --port 8001` |
| "Closed for the day" when you start | That is the lock, remembered from your last run today. Tap **Demo only: start again** |

To host your own copy, or to add Google sign-in, see [Details](docs/DETAILS.md).
