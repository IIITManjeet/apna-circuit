# Details

Everything that did not need to be on the front page. Start with the [README](../README.md).

## What is here

- **Learn** (`/learn`): 13 short lessons on options, risk, charges and scams. Each ends with one question. Facts that change carry their source and the date we checked them.
- **Practise** (`/app`): two questions before the first buy, then the promise, the limits, the call and the lock. After every loss the next BUY pauses: it asks what you just lost, in rupees, and whether the next trade will win it back.
- **My mistakes** (`/notes`): say or type what went wrong. It is matched with similar mistakes from before. Notes stay in your browser.
- **Community** (`/community`): anyone can say what did not work, without signing in. It is shown only if they agree and the maker approves it, praise or complaint, with what we changed.
- **News**: headlines from SEBI's and RBI's own feeds, with links. No summary and no opinion. Orders that name private people are left out.
- **These exist**: kill switches, loss-based exits, SEBI Check, SCORES and other help many traders never hear of.

## How a day goes

1. **Vaada.** "Agar do loss hue, toh main band karunga, kyunki recover karne mein aur doobta hoon."
2. **Watch.** Losing trades, booked loss, number of trades and stop time are counted by plain code. In practice, open loss counts too. On a real day we only know what you tell us.
3. **Call.** At the limit a bell rings, your recording plays, and you are asked: "Ab kya badal gaya?"
4. **Close.** You close any open position yourself. The app never sells for you.
5. **Band.** Locked till tomorrow, even if you ignore the call. There is no unlock button. In this demo, a new tab starts a new day.

## Trades from the broker

Nobody wants to type a loss. So the [`brokers`](../apna_circuit/brokers) folder reads finished trades from a broker, and the day counts them without help.

Every broker sits behind one shape ([`base.py`](../apna_circuit/brokers/base.py)). A plug-in only turns the broker's own words into a `Fill`, and says how to send a small test order. The counting, the limits on asking, the error handling and the page are the same for all. The tests run the same day through every broker's format and expect the same answer.

| Broker | Takes a test order | Gives trades back | Tried on their test server |
|---|---|---|---|
| Sample (we invented it, open to anyone) | not needed | yes | not needed |
| Dummy (`/broker`, our own screen where you trade yourself. Orders stay in your browser) | not needed | yes | not needed |
| Dhan | yes | yes | no. Its token page now asks for a Dhan login, and we have no account |
| Zerodha (Kite Connect) | yes, LIMIT only | yes | no. Their staff said in November 2026 that it was not open to users yet |
| Upstox | yes | **no** | no, we have no account. It can check the connection, but not count |

We found no public test server for Groww, Angel One or FYERS. Kotak Neo gives one on request. They are not written.

**To add a broker:** copy a plug-in of about 40 lines, set its test address, its setting, `fill()` and `order()`, and list it in `__init__.py`. If it needs a change anywhere else, that is a fault in the layer.

A broker is offered on the page only if its token is set on the server: `DHAN_SANDBOX_TOKEN`, `ZERODHA_SANDBOX_TOKEN` or `UPSTOX_SANDBOX_TOKEN`. A token never goes to the page, and it expires. We have not found out if test orders fill when the market is closed.

A trade runs from no position back to no position, however many orders it took. The result is before charges. A test account is shared by everyone, so each person sees only the orders they sent from the page. The page must be open in front: in another app it cannot look, and it cannot ring. A position that is only partly closed is not counted until it is fully closed. If you sell something bought on an earlier day, it looks like a new open position, and buying it back the same day would give a wrong result. Both must be solved before a real account is connected. Commodity and currency are not counted yet, and the page says so. If the broker does not answer, the page says that trades are not being counted.

After a loss the page asks what you are thinking. Your voice is for that, not for data entry. Test days are kept apart from your real day.

**For a real account later:** each person would log in on the broker's own page, which needs partner credentials that the broker issues. We do not know yet who gets them. Orders placed through an API need a fixed address, but this only has to read.

## Check before you pay

Paste a message, add a screenshot of it, or say it (after signing in) at `/check`. Fixed rules look for eleven signs of investment fraud, taken from SEBI's warnings and other common tricks. Sarvam Prism then judges each sign by meaning and points at the sentence that shows it. It can add a sign, and it can drop one of ours only when it is confident that the sign is not there. Every explanation is written by us. The page never says that a message is safe.

**How well it works.** `python tools/bench_check.py` scores 150 messages we wrote, in 10 languages, from recorded replies. On the final 50, written after the thresholds were fixed: 30 of 30 scams caught, and 3 of 20 ordinary messages flagged, one of them a genuine margin notice. A separate tester who had not seen the checker then wrote 40 more in 8 languages: 19 of 20 scams caught, 3 of 20 ordinary messages flagged. It missed a "wrong number" hello that asks for nothing yet. Real messages may do worse. We have not tested on any yet.

**What it costs.** One request asks all the questions: about 900 tokens and 0.3 seconds, plus one short request to find the sentences. Sarvam-105B with reasoning did about as well but took 7.5 seconds. A message judged once is answered from a hash map in memory, keyed by a fingerprint, so a popular forward is paid for once per server. The browser also remembers what it checked on that page.

**Privacy.** A tradebook file is cut down in your browser to five columns: symbol, buy or sell, quantity, price and time. Those go to our server for the sum, are not kept, and never go to Sarvam. A screenshot is sent to Sarvam as it is, and Sarvam keeps it for up to 45 days. The page says so beside the button. In typed messages, phone numbers, account numbers and UPI names that we recognise are covered before the text leaves our server. Screenshots and recordings are not covered. An unusual way of writing one can still slip through. No check is stored unless a person signs in and turns saving on. Saved checks are locked on their device first (AES-256-GCM, `static/vault.js`) with a private code that we never receive, so new checks are stored only as locked text. Checks saved before this existed are locked the next time that person opens the page. If they lose the code, nobody can open them. Sarvam and our server still see a message while it is being checked: that part cannot be locked, because it has to be read. Signing in stores the Google account details, such as the email, the picture and voice they chose, the lessons they finished, the dates of the last 120 days they closed, how many trades they left, and how many checks they used today. Addresses are kept in the server's memory for the free limits. Feedback is stored when someone sends it. The database rules are in `db/schema.sql`.

**Sign-in.** Anyone can check ten typed messages and three screenshots a day with Sarvam. People on the same internet connection share this. After signing in with Google it is 20 checks a day, ten of them screenshots, and voice too. On each running server, guests together share 300 checks and 60 screenshots a day. People who signed in share another 400 turns and 60 screenshots. A restart clears these counts. A screenshot with more than 2,000 letters is read at the start and at the end, and the page says so. With your own key there is no limit. "I have already sent money" and the 1930 steps never need an account. If Supabase does not answer, people are treated as guests. If Sarvam does not answer, only the fixed rules run, and the page says so.

## Profile

**Replies in your own voice.** After you record a promise, a box asks if the replies may be in your voice too. It is off by default, and the server also refuses without that yes. Then:

- Only our own fixed sentences are spoken in your voice. Words you typed or said on the call are never put into it. Where a reply quotes the morning, the page plays your real recording.
- Each reply is heard back by Saaras before it plays. If the words are wrong, or making and checking it takes too long (8 seconds to make it, 5 to check it), the Bulbul reply plays instead. It was made at the same time, so nothing is lost.
- Lines under 40 letters stay with Bulbul. So does any reply about distress.
- The clip is sent with one request and dropped. We do not create a saved voice. On a practice day it lives in the browser tab. On a real day it stays in the browser until the app is next opened on another day. "Delete my recording" removes it at once.
- It adds about two seconds to a reply.
- The page asks if it is your own voice and if you are 18 or older. We cannot check either.

A person can pick one of twelve pictures (Bablu is the default) and one of four Bulbul voices, two men and two women, for the call. Choices stay in the browser, and follow the account after sign-in. Where Hindi, Gujarati or Punjabi grammar depends on the speaker, our own sentences change with the voice. The trader's words never do. The pictures are original (`tools/avatars.py`).

## For people who cannot see, hear or type easily

- Every lesson has a "Listen" button, and it reads the "Also know" notes too. It says what the picture shows too. All 13 lessons are recorded in English and Hinglish with Sarvam Bulbul (`tools/lesson_voices.py`), so listening costs no credits.
- "Hear this chart" plays the shape of a chart as sound: higher is a gain or a higher price.
- Screen readers hear each order, its result and how many losses there are today. Focus moves to each new screen.
- Everything said on the call is also written. The promise and notes can be spoken or typed.
- Checked with axe-core in English and Hinglish: no issues found. Not yet tested by a blind trader, or with VoiceOver on a phone.

## Languages

Choose the language of the call: Hindi/Hinglish, English, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi,
Tamil or Telugu. Your own words are quoted exactly as you said them, never translated. With English, the whole page is in English.
With the others, only the call changes. The page stays in the language it was in, Hinglish or English.
The call's sentences are fixed for each language, so no model can change them. They still need review by native speakers.

## Bring your own Sarvam key

The live site gives 8 free voice turns for each practice day, about one round, and 30 on a real day. One internet address can use 64 in an hour and 160 in a day. After that, open "Apni Sarvam key lagaiye" and paste your own key,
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

## Host it on Vercel

Import this repo and set `SARVAM_API_KEY`. The server does not store a visitor's day: it is kept in their own browser,
signed. Accounts, saved checks and feedback are stored in Supabase, as described above. Recordings are sent to Sarvam to be understood and are not saved by us. Use per visitor is capped.
After changing the page, run `python build_public.py`.

Bablu, Lalach and their story are original drawings. Fonts: Rozha One, Mona Sans and Anek Devanagari (OFL). Icons: Phosphor (MIT). Sign-in: supabase-js (MIT).
The landing, lesson and notes pages are written by `tools/pages.py`.
