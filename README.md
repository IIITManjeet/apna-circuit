# Apna Circuit

![Your own voice calls you before the next bad trade](assets/banner.jpg)

**Track: Save More Money**

In the morning, you say your limit aloud. When you hit it, the open page rings, and it is you, from that morning. Trading then stays closed for the day.

It is a New Year resolution you can keep: **save more money, by stopping at your own limit.**

**[Try it live](https://apna-circuit-tau.vercel.app)** (pretend money, no sign-in to start) | **[Watch the 2-minute demo](https://youtu.be/dDgh9YZICLs)** | **[Set it up](#run-it-yourself)** | **[Details](docs/DETAILS.md)** | Built solo for the Sarvam Year-End Hackathon

![The morning promise, the call, and a checked scam message](assets/screens.jpg)

## 1. Does it work? Try it in two minutes

| Do this | You will see |
|---|---|
| Open [Practise](https://apna-circuit-tau.vercel.app/app). Say *"If I take two losses, I will stop, because this is my family's money"*, or tap **Use an example promise** | Your limit and your reason, found in your own words |
| Seal it, then tap **Demo: skip to the call** | Two losing trades, and then the screen rings |
| Pick up, and try to talk your way out | It answers with your own words. The lock does not move |
| Open [Check](https://apna-circuit-tau.vercel.app/check) and tap **Try an example**, or **Use a screenshot** | The signs of fraud, each with the exact words that show it |

Say the promise yourself if you can. The example has no recording, so only your own promise comes back in your own voice. Each visitor gets one free voice round. After that, you can type, or add your own Sarvam key.

**338 automated tests** run on every change. When Sarvam cannot be reached, you can still set a limit by hand. The lock and the 1930 fraud helpline steps still work, and a check says that it was not done properly.

## 2. How Sarvam does the work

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

| Sarvam product | What it does here |
|---|---|
| **Saaras v4** | Hears the promise and every answer, even when Hindi and English are mixed |
| **Sarvam-105B** | Finds the limit and the exact reason, and what an excuse really means |
| **Sarvam Prism** | Judges eleven signs of fraud in one request, and watches the call for distress |
| **Sarvam Vision** (Document AI) | Reads a screenshot of a message |
| **Bulbul v4** | Speaks on the call in four voices, and reads all 13 lessons |
| **Instant Voice Cloning** | If you agree, the longer replies on the call are in your own voice. It is off until you tick the box |
| **Mayura** | A second try when a language is hard to understand: it turns the words into English. Never shown |
| **EmbeddingGemma** on Token Factory | Finds when you are repeating an old mistake |

When a Sarvam model has worked, the app shows **Sarvam at work**: the models that really answered just now, and how long they took.

**One thing is kept away from AI on purpose: the lock.** It is plain code ([`day.py`](apna_circuit/day.py)), so nobody can talk a model into opening it. Every sentence of the call is written ahead of time ([`talk.py`](apna_circuit/talk.py)). It never gives a tip.

The call speaks **Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil and Telugu**, and English.

## 3. Who it helps

In FY26, **87.7% of individual traders** in equity futures and options lost money after costs ([SEBI, August 2026](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf)). Knowing your limit is easy. Stopping at it is the hard part.

Apna Circuit adds a pause at the three moments when the money goes:

1. **Before you buy.** BUY stays closed until you know what you can lose. Thirteen short lessons explain the rest.
2. **After a loss.** The next BUY asks: how much is gone, and will the next trade win it back?
3. **Before you pay a stranger.** Paste a "sure profit" message or add a screenshot. After signing in, you can also say it aloud.

**On a real trading day.** [Real day mode](https://apna-circuit-tau.vercel.app/app?real) works beside any broker, with no key and no connection. After each trade, you say one line:

> *"Paanch sau gaya, ab recover karta hoon."* (I lost five hundred, I will recover it now.)

| Sarvam | From that one line |
|---|---|
| Saaras | Hears it |
| Sarvam-105B | Finds the loss, ₹500. You say if it is right before it counts |
| Prism | Notices words that sound like chasing a loss |
| EmbeddingGemma | Looks for the same mistake in your old notes |
| Voice Cloning | Suggests a pause in your own voice, **before** your limit, if you allowed it |

The pause is only a suggestion. Your own limit is what closes the day, and then the app shows how to turn on the kill switch at Zerodha, Upstox, Groww or Dhan. On an iPhone, the page can open by itself whenever you leave your broker's app. It cannot stop your real trading by itself, and it depends on you telling the truth.

## 4. What is different

- The voice that stops you is **yours**, with **your** reason. It is not a warning from an app.
- The app quotes you and never argues, so there is nothing to win against.
- If your limit is in rupees, an open loss counts too, so holding on does not hide it.
- It can be used by listening, by typing, or by keyboard alone. Even the charts can be heard.

## 5. What we tested, and what we found

| Test | Result |
|---|---|
| 50 messages we wrote after its thresholds were fixed | 30 of 30 scams caught, 3 of 20 ordinary ones flagged |
| [40 messages](tools/messages40.json) by an AI tester that had not seen the checker | 19 of 20 scams caught, 3 of 20 ordinary ones flagged |
| 26 answers in 6 languages, sorted by Sarvam-105B | 26 of 26 right |
| Seven replies in a cloned voice, in 4 languages, using AI voices as the people | All seven had the right words, and each was closest to the right person. Very short Hindi lines went wrong in 7 of 8 tries, so Bulbul says those |
| [40 sentences](tools/told40.json) about a trade, in 8 languages, written after its limits were set | First run: 34 of 40 trades right, 11 of 11 warning signs noticed, 1 of 29 calm ones flagged. After fixes on the same set: 38, 11 and 0 |
| 16 of them spoken aloud by AI voices | 15 fully right, about 1.3 seconds after the person stops |
| Six sample chat screenshots | All read correctly. Five of five scams caught, the family chat was not flagged |
| Six AI testers told to break the app | They found real bugs. The serious ones are now fixed ([#9](https://github.com/IIITManjeet/apna-circuit/pull/9), [#10](https://github.com/IIITManjeet/apna-circuit/pull/10), [#11](https://github.com/IIITManjeet/apna-circuit/pull/11), [#16](https://github.com/IIITManjeet/apna-circuit/pull/16)) |

These sets are small, and an AI helped to write them. Real scams may be harder.

**Your privacy.** Your recording goes to Sarvam to be understood. We do not keep it, and your browser does. Sarvam may keep what it receives, under its own rules. If you ask for replies in your own voice, the first 15 seconds of your recording go to Sarvam again with each reply. No voice is saved in our app. New saved checks are encrypted on your own device before they are stored, so we cannot read them. In typed messages, the phone, account and UPI details that we recognise are covered before they go to Sarvam. [More on privacy](docs/DETAILS.md#check-before-you-pay).

## What it does not do yet

- **No real broker is connected.** The practice market uses pretend money, and on a real day you tell it your own results.
- We have not shown that it changes habits. That needs real traders. [Tell us what did not work](https://apna-circuit-tau.vercel.app/community).
- A limit on the number of losses counts only closed trades. It is for people who only buy options. Results are before charges.
- A real day stays in your browser until the next day, on one device. Clearing the browser removes it. The amounts you enter pass through our server to be counted, and we do not store them.
- The practice day lives in one browser tab. A new tab, or "Demo only: start again", gives a new day. A real broker's lock would not work like that.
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

Open **http://localhost:8000**, go to Practise, and tap **Use an example promise**. Use `localhost`, not an IP address, because browsers allow the microphone only there or on https.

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
