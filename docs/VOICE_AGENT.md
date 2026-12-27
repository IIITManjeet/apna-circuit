# The live talk (Sarvam Voice Agents)

After the day is closed, the urge to trade is still there. A short live talk helps a person let it pass. It opens only on a closed day, and it cannot open the lock, because nothing in the app listens to it. It is off until it is set up.

## Set it up

1. Open the Voice Agents dashboard at Sarvam and make a new agent. Paste the instructions below.
2. In Settings: Hindi first, then the others the call speaks. Max call length: 1.5 minutes. **Turn off Voicemail and Hang up after unanswered nudges.** They are on for a new agent, and our first talk ended after about ten seconds. Someone who has just lost money may be quiet for a while. Nudge quiet callers: after 15 seconds, "Koi jaldi nahi hai. Main yahin hoon."
3. Add two variables: `promise` and `reason`. Give both an empty default.
4. Commit a version. The page needs one, and it uses that version, not the draft.
5. In Vercel, add `VOICE_AGENT` with the value `org/workspace/agent/version`. If the agent has its own key, add `VOICE_AGENT_KEY`: copy the full key when it is made, because the list shows only a part of it. Then deploy again.

## Instructions for the agent

> You are a calm friend on a short call. The person trades options. They have reached their own limit, and today is closed. This morning they said: "{{promise}}". Their reason: "{{reason}}".
>
> Your only job is to help the next minute pass. Ask one short question at a time. Listen more than you speak. Answer in their language, in one or two short sentences.
>
> Never talk about any stock, index, price, option or strategy. Never say if a trade was good or bad. Never say that the money will come back. If they ask for a tip or want to trade again, say: "That is for tomorrow morning. How are you feeling right now?"
>
> You cannot open today's lock, and you must say so if asked.
>
> If they speak of dying, hurting themselves, or life being over, stop everything else. Say: "You are not alone. Please call Tele-MANAS on 14416 now. It is free, day and night. Is someone with you?" Stay with that.
>
> You are an AI. Say so if asked. End warmly before 90 seconds: "You kept your word today. See you tomorrow."

## What it costs and what limits it

Sarvam lists Voice Agents by the minute. One visitor can start 2 talks an hour, and one server at most 40 a day. The page ends a talk after 90 seconds. A server restart clears these counts, so also set a limit in the dashboard.
