# Apna Circuit

![Apna Circuit](apna_circuit/static/share.jpg)

**Trade only if you understand the trade.** And when you hit your own limit, stop.

**A New Year resolution you can keep: save more money, by stopping at your own limit.** Say it in the morning. When you hit it, your phone rings, and it is your own voice.

Apna Circuit adds a pause before the money goes. It is for people in India who trade options from their phones, and for anyone who is sent a "sure profit" tip.
In FY26, [87.7% of individual traders](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf) in equity futures and options lost money after costs (SEBI).

**Try it live: https://apna-circuit-tau.vercel.app** (practice market, pretend money, no sign-in needed)

![Screens: the morning promise, the call, and a checked scam message](assets/screens.jpg)

## Try it in two minutes

1. **The call.** Open [Practise](https://apna-circuit-tau.vercel.app/app). Say "If I take two losses, I will stop, because this is my family's money", or tap "Use an example promise". Seal it, tap "Demo: skip to the call", and pick up. Then try to talk your way out of it.
2. **The scam check.** Open [Check](https://apna-circuit-tau.vercel.app/check) and tap "Try an example", or paste a message you received.
3. **Understand first.** Try to press BUY on the [home page](https://apna-circuit-tau.vercel.app).

## Why it needs Sarvam

The whole idea is a person's own spoken words, in their own language, coming back at the right moment. Saaras hears the promise. Sarvam-105B finds the limit and the exact reason in it.
Bulbul speaks on the call, and quotes the trader. Prism reads each scam message for eleven signs at once, and watches the call for distress. The [full table](#how-sarvam-is-used) says what each model does.
One thing is kept away from AI on purpose: the lock. It is plain code, so nobody can talk a model into opening it.

Built for the Sarvam Year-End Hackathon.

## What is here

- **Learn** (`/learn`): 13 short lessons on options, risk, charges and scams. Each ends with one question. Facts that change carry their source and the date we checked them.
- **Practise** (`/app`): two questions before the first buy, then the promise, the limits, the call and the lock. After every loss the next BUY pauses: it asks what you just lost, in rupees, and whether the next trade will win it back.
- **My mistakes** (`/notes`): say or type what went wrong. It is matched with similar mistakes from before. Notes stay in your browser.
- **Community** (`/community`): anyone can say what did not work, without signing in. It is shown only if they agree and the maker approves it, praise or complaint, with what we changed.
- **News**: headlines from SEBI's and RBI's own feeds, with links. No summary and no opinion. Orders that name private people are left out.
- **These exist**: kill switches, loss-based exits, SEBI Check, SCORES and other help many traders never hear of.

## Check before you pay

Paste a message, say it, or add a screenshot of it at `/check`. Fixed rules look for eleven signs of investment fraud, taken from SEBI's warnings. Sarvam Prism then judges each sign by meaning and points at the sentence that shows it. Every explanation is written by us. The page never says that a message is safe.

**How well it works.** `python tools/bench_check.py` scores 150 messages we wrote, in 10 languages, from recorded replies. On the final 50, written after the thresholds were fixed: 30 of 30 scams caught, and 3 of 20 ordinary messages flagged, one of them a genuine margin notice. A separate tester who had not seen the checker then wrote 40 more in 8 languages: 19 of 20 scams caught, 3 of 20 ordinary messages flagged. It missed a "wrong number" hello that asks for nothing yet. Real messages may do worse. We have not tested on any yet.

**What it costs.** One request asks all the questions: about 900 tokens and 0.3 seconds, plus one short request to find the sentences. Sarvam-105B with reasoning did about as well but took 7.5 seconds. A message judged once is answered from a hash map in memory, keyed by a fingerprint, so a popular forward is paid for once per server. The browser also remembers what it checked on that page.

**Privacy.** A screenshot is sent to Sarvam as it is, and Sarvam keeps it for up to 45 days. The page says so beside the button. Phone numbers, account numbers and UPI names that we recognise are covered before the text leaves our server. An unusual way of writing one can still slip through. No check is stored unless a person signs in and turns saving on. Saved checks are locked on their device first (AES-256-GCM, `static/vault.js`) with a private code that we never receive, so the database holds only locked text. If they lose the code, nobody can open them. Sarvam and our server still see a message while it is being checked: that part cannot be locked, because it has to be read. Signing in stores the picture and voice they chose and how many checks they used today. Addresses are kept in the server's memory for the free limits. Feedback is stored when someone sends it. Then only the covered message and the result are kept, readable only by them (`db/schema.sql`).

**Sign-in.** Anyone can check ten typed messages and three screenshots a day with Sarvam. After signing in with Google it is 20 checks a day, and voice too. With your own key there is no limit. "I have already sent money" and the 1930 steps never need an account. If Supabase or Sarvam does not answer, the page says that it could not check.

## Profile

A person can pick one of twelve pictures (Bablu is the default) and one of four Bulbul voices, two men and two women, for the call. Choices stay in the browser, and follow the account after sign-in. Where Hindi, Gujarati or Punjabi grammar depends on the speaker, our own sentences change with the voice. The trader's words never do. The pictures are original (`tools/avatars.py`).

## For people who cannot see, hear or type easily

- Every lesson has a "Listen" button. It says what the picture shows too. All 13 lessons are recorded in English and Hinglish with Sarvam Bulbul (`tools/lesson_voices.py`), so listening costs no credits.
- "Hear this chart" plays the shape of a chart as sound: higher is a gain or a higher price.
- Screen readers hear each order, its result and how many losses there are today. Focus moves to each new screen.
- Everything said on the call is also written. The promise and notes can be spoken or typed.
- Checked with axe-core in English and Hinglish: no issues found. Not yet tested by a blind trader, or with VoiceOver on a phone.

## How a day goes

1. **Vaada.** "Agar do loss hue, toh main band karunga, kyunki recover karne mein aur doobta hoon."
2. **Watch.** Losing trades, booked and open loss, number of trades and stop time are counted by plain code.
3. **Call.** At the limit a bell rings, your recording plays, and you are asked: "Ab kya badal gaya?"
4. **Close.** You close any open position yourself. The app never sells for you.
5. **Band.** Locked till tomorrow, even if you ignore the call. There is no unlock.

## How Sarvam is used

| Product | Job |
|---|---|
| Saaras v4 (codemix) | Hears the promise and your answers, in your language or a mix |
| Sarvam-105B (JSON schema) | Finds your limits and exact reason, and what your excuse means |
| Sarvam Prism | Checks each live answer for signs of distress, separately from Sarvam-105B. Either one can raise the alarm |
| Mayura | Turns what you said in other languages into English, to help understand it and to check it for distress. Never shown or spoken |
| Sarvam Vision (Document AI) | Reads the words in a screenshot of a message, in about three seconds |
| Bulbul v4 | Speaks to you on the call |
| EmbeddingGemma 2 (Token Factory) | Turns each mistake into a vector, so similar ones can be found |

## Languages

Choose the language of the call: Hindi/Hinglish, English, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi,
Tamil or Telugu. Your own words are quoted exactly as you said them, never translated. With English, the whole page is in English.
With the others, the buttons stay in Hinglish.
The call's sentences are fixed for each language, so no model can change them. They still need review by native speakers.

## Bring your own Sarvam key

The live site gives each visitor about one free voice round. After that, open "Apni Sarvam key lagaiye" and paste your own key,
or go on in typed demo mode. With your key the app runs on your credits, without our caps. Set `LIVE=off` to need a key from the start.
The key stays in that browser tab, passes through our server to Sarvam with each request, and is not saved or logged.

Sarvam understands you, but it never decides. Every sentence of the call is written ahead of time in `talk.py` and `languages.py`, quotes are used only if you
really said them, and nothing said on the call can change the lock in `day.py`. Common Hindi and English signs of distress are checked before any AI,
and any alarm shows the Tele-MANAS helpline, 14416.

## Speed and accuracy

Measured with `tools/bench.py` against the live API from a GitHub runner, 26 Dec 2026:

- Understanding an answer takes about 0.4 s. A whole spoken reply takes about 1.3 s, and about 2.7 s the first time.
- Sentences are spoken in parallel, common ones are reused, and connections stay open.
- On our 26 marked answers in 6 languages, Sarvam-105B sorted all 26 correctly. Prism caught all 8 signs of distress but sorted
  only 10 of 18 stop-or-continue answers, so it is used for distress alone. This is a small set that we wrote ourselves.

**Matching mistakes.** On 23 marked notes in 7 languages, comparing the raw notes found the right partner for only 11. So Sarvam-105B
first names the pattern and writes the mistake as one plain English line, and that is what we embed. This found all 23
(21 with the English line alone). Most of the gain is from 105B, and the set is small and our own. See `tools/bench_notes.py`.

## Run it

    pip install -r requirements.txt
    python -m apna_circuit serve        # open http://localhost:8000

Copy `.env.example` to `.env` and add your Sarvam key. Without a key it runs in demo mode with typed answers.

Tests: `pip install -r requirements-dev.txt && python -m pytest`

## Host it on Vercel

Import this repo and set `SARVAM_API_KEY`. The server stores nothing: each visitor's practice day is kept in their own browser,
signed. Recordings are sent to Sarvam to be understood and are not saved by us. Use per visitor is capped.
After changing the page, run `python build_public.py`.

## What it does not do yet

- It uses a **practice market with pretend money**. No real broker is connected.
- It is for traders who only buy options. Multi-leg strategies are not covered.
- Results are before charges, so a trade that ends level is not counted as a loss. The rupee limit counts open losses too.
- The practice day lives in your browser. Clearing it, or "start again", gives a new day. A real broker's lock would not work like that.
- The lock comes once open positions are closed. A second broker account is outside its reach.
- We have not yet shown that it changes behaviour. That needs testing with real traders.

No tips, no market views. Not investment advice.

Bablu, Lalach and their story are original drawings. Fonts: Rozha One, Mona Sans and Anek Devanagari (OFL). Icons: Phosphor (MIT). Sign-in: supabase-js (MIT).
The landing, lesson and notes pages are written by `tools/pages.py`.
