// The page is written in Hinglish. When English is chosen, this swaps each text for its English one.
(() => {
  const EXACT = {
    'Aapki profile': 'Your profile', 'Seedhe content par': 'Skip to content', 'Practice din': 'Practice day', 'Chart suniye': 'Hear this chart', 'Apna Circuit ka call': 'Call from Apna Circuit',
    'Vaada baaki': 'Promise due', 'Data ruka hai': 'No data', 'Sirf exit': 'Exit only', 'Lock lag raha': 'Locking', 'Band': 'Closed', 'Market band': 'Market closed',
    'Vaada Patra, sirf aaj ke liye': 'My promise, for today only', 'Main, aaj apni limit par rukunga.': 'Today, I will stop at my limit.',
    '“Agar do loss hue, toh main band karunga, kyunki…”': '“If I take two losses, I will stop, because…”',
    'Call kis bhasha mein aaye? / Call language': 'Language', 'Apna vaada boliye': 'Say your promise', 'Phir se boliye': 'Say it again', 'Ho gaya': 'Done',
    'Awaaz mil gayi. Ab limit chuniye.': 'Got your voice. Now choose your limit.', 'Likh kar bharein': 'Fill it in', 'Kitne loss ke baad band': 'Stop after how many losses',
    'Wajah': 'Reason', 'Ticket banaiye': 'Make my ticket', 'Likh kar batana hai': 'Type it instead', 'Aaj ka vaada': 'Today’s promise',
    'Abhi awaaz samajhna band hai. Neeche apni Sarvam key lagaiye, ya limit likh kar demo dekhiye. Aapki awaaz phir bhi call par bajegi.': 'Voice understanding is off right now. Add your own Sarvam key below, or type a limit to see the demo. Your voice will still play on the call.',
    'Apni Sarvam key lagaiye': 'Add your Sarvam key', 'Aapki Sarvam key lagi hai': 'Your Sarvam key is in use', 'Awaaz ke liye apni Sarvam key lagaiye': 'Add your Sarvam key to use voice',
    'Ek round free hai. Uske baad apni Sarvam key lagaiye': 'One round is free. After that, add your Sarvam key', 'Key check karke lagaiye': 'Check and use this key', 'Meri key hataiye': 'Remove my key',
    'Key se app aapke Sarvam credits par chalta hai, hamari limit ke bina. Key sirf isi tab mein rehti hai. Har request par hamare server se hokar Sarvam ko jaati hai, hum use save nahi karte. Key': 'With a key, the app runs on your Sarvam credits, without our limits. The key stays in this tab only. It passes through our server to Sarvam with each request, and we do not save it. Get a key from the',
    'se milti hai.': '.', 'Practice market, pretend paisa. Sirf option khareedne walon ke liye.': 'Practice market, pretend money. Only for people who buy options.',
    'Vaada Patra': 'My promise', 'MANZOOR': 'SEALED', 'BAND': 'CLOSED', 'Limit lagne ke baad': 'After the limit, trading is', 'aaj ke liye band.': 'closed for today.',
    'Koi unlock nahi. Khuli position aap khud band karenge.': 'There is no unlock. You close any open position yourself.', 'Mohar lagaiye, yahi mera vaada hai': 'Seal it, this is my promise', 'Dobara boliye': 'Say it again',
    'Wajah nahi mili. Bolenge toh call par yaad dila paunga.': 'No reason found. If you give one, I can remind you on the call.', 'Kis par': 'On whom', 'Main khud': 'Myself', 'Loss ke baad band': 'Stop after losses',
    'Rupaye ka loss': 'Loss in rupees', 'Trade, bas itne': 'Most trades', 'Is time ke baad band': 'No trades after', 'Validity': 'Valid', 'Aaj, cancel nahi hoga': 'Today, cannot be cancelled',
    'Recording isi browser mein rehti hai, hum save nahi karte.': 'The recording stays in this browser. We do not save it.', 'Aapki awaaz samajhne ke liye Sarvam ko jaati hai. Recording isi browser mein rehti hai, hum save nahi karte.': 'Your voice goes to Sarvam to be understood. The recording stays in this browser. We do not save it.',
    'Circuit lag gaya. Khuli position aap khud band kijiye, phir aaj ke liye lock.': 'Circuit hit. Close your open position yourself, then it locks for today.', 'Call par wapas jaaiye': 'Back to the call', 'Mera circuit': 'My circuit',
    'loss wale trade': 'losing trades', 'trade': 'trades', 'Demo: daam girao': 'Demo: drop the price', 'Demo: seedha call tak chaliye': 'Demo: skip to the call', 'Ek minute: vaada boliye, seedha call tak chaliye, phir jawab dijiye.': 'One minute: say your promise, skip to the call, then answer it.', 'Misaal wala vaada lijiye': 'Use an example promise', 'Loss wale trade ho rahe hain, jab tak limit na lage.': 'Making losing trades until your limit is hit.', 'Position nahi': 'No position', 'Koi khuli position nahi': 'No open position', 'Abhi koi order nahi': 'No orders yet',
    'Practice market: pretend paisa, banaye hue daam. Har order par ghadi 4 minute aage.': 'Practice market: pretend money, made-up prices. Each order moves the clock 4 minutes.', 'Practice market, pretend paisa': 'Practice market, pretend money', 'Pehle vaada, phir trade': 'First the promise, then the trade',
    'Aap akele nahi hain. Kisi apne se abhi baat kijiye.': 'You are not alone. Please talk to someone close to you now.', 'Tele-MANAS, 24 ghante:': 'Tele-MANAS, 24 hours:', 'Aaj ka hisaab, charges se pehle': 'Today’s account, before charges',
    'Trading band. Aap zaroori hain.': 'Trading is closed. You matter.', 'Aaj ke liye band. Kal milte hain.': 'Closed for today. See you tomorrow.', 'Subah kaha': 'You said', 'Limit lagi': 'Limit hit', 'nahi': 'no', 'Loss wale': 'Losing', 'Booked result': 'Booked result',
    'Mann ki baat': 'What pulled you', 'Dhyan dein': 'Please note', 'Kuch der main dekh nahi paya': 'I could not watch for some time', 'Meri recording mita dijiye': 'Delete my recording', 'Demo: phir se shuru kijiye': 'Demo only: start again', 'Kaisa laga? Do minute mein bataiye': 'How was it? Tell us in two minutes',
    'Investment advice nahi. “Phir se shuru kijiye” sirf demo mein hai, asli broker ke saath nahi hoga.': 'Not investment advice. “Start again” is only in the demo, not with a real broker.',
    'Subah wale aap ka call hai.': 'This morning’s you is calling.', 'Uthaiye': 'Pick up', 'Na uthayein, tab bhi limit wahi rahegi.': 'The limit stays, even if you do not pick up.', 'Call chal raha hai': 'On the call', 'Jawab boliye': 'Say your answer',
    'Ya likh dijiye': 'Or type it', 'Bhejiye': 'Send', 'Call band karein': 'End call', 'Call khatam': 'Call over', 'Theek hai': 'Okay', 'Aap, aaj subah (aapki awaaz)': 'You, this morning (your voice)', 'Aap, aaj subah': 'You, this morning',
    'Kuch gadbad hui.': 'Something went wrong.', 'Connect nahi ho paaya. Internet dekh kar phir koshish kijiye.': 'Could not connect. Check your internet and try again.', 'Server ne jawab nahi diya.': 'The server did not answer.', 'Server se baat nahi ho rahi': 'Cannot reach the server', 'Mic nahi mila. Aap likh kar bhi aage badh sakte hain.': 'No microphone found. You can also type.',
    'Demo mode sun nahi sakta. Apna jawab likhiye.': 'Demo mode cannot hear. Please type your answer.', 'Yeh Sarvam key jaisi nahi lagti.': 'That does not look like a Sarvam key.', 'Sarvam ne aapki key nahi maani. Key ya uske credits dekh lijiye.': 'Sarvam did not accept your key. Please check the key or its credits.',
    'Awaaz samajh nahi aayi. Phir se boliye ya likhiye.': 'I could not understand that. Please say it again or type it.', 'Apni limit boliye ya likhiye.': 'Say or type your limit.', 'Kuch sunai nahi diya. Likh kar bhejiye.': 'I heard nothing. Please type it.',
    'Recording bahut badi hai. 25 second se kam boliye.': 'That recording is too long. Keep it under 25 seconds.', 'Pehle apni key daaliye.': 'Enter your key first.', 'Is mein koi position nahi hai.': 'There is no position in this.', 'Pehle aaj ka vaada.': 'First, today’s promise.',
    'Rukne ka time 9:15 aur 3:30 ke beech hona chahiye.': 'The stop time must be between 9:15 and 3:30.', 'Limit lag chuki hai. Ab sirf band kar sakte hain.': 'Your limit is hit. You can only close now.', 'Pehle apna vaada boliye.': 'Say your promise first.',
    'Aapki purani note': 'Your earlier note', 'Aaj kya galat hua?': 'What went wrong today?', 'Likh lijiye. Agli baar wahi galti ho, toh yaad dilayenge.': 'Write it down. If the same mistake comes back, we will remind you.',
    'Samajh aaye, tabhi trade.': 'Trade only if you understand the trade.', 'Samajh gaya, BUY': 'I understand, BUY', 'Abhi nahi': 'Not now', 'Jab NIFTY upar jaaye': 'When NIFTY goes up', 'Jab NIFTY neeche jaaye': 'When NIFTY goes down',
    'CE yaani call. Yeh NIFTY ke upar jaane par badhta hai.': 'CE means call. It gains when NIFTY goes up.', 'PE yaani put. Yeh NIFTY ke neeche jaane par badhta hai.': 'PE means put. It gains when NIFTY goes down.', 'Yeh lesson padhiye': 'Read this lesson',
    'Sabse zyada kitna doob sakta hai?': 'What is the most you can lose?', 'Kuch nahi, rukne se wapas aa jayega': 'Nothing, it comes back if I wait', 'Expiry tak option zero ho sakta hai. Rukna koi guarantee nahi.': 'An option can go to zero by expiry. Waiting is no guarantee.',
    'Kya agla trade yeh loss wapas laayega?': 'Will the next trade win this loss back?', 'Pata nahi. Woh ek naya risk hai': 'Nobody knows. It is a new risk', 'Haan, bas ek achha trade chahiye': 'Yes, I just need one good trade',
    'Market ko aapke loss ka pata nahi. Agla trade bhi doob sakta hai.': 'The market does not know about your loss. The next trade can lose too.',
    'Meri khuli position band kijiye': 'Close my open position', 'Position band ho gayi. Aaj ke liye lock.': 'Position closed. Locked for today.',
    'Aur khareedne se kya hoga?': 'What will buying more do?', 'Average theek hoga, risk wahi rahega': 'Fix my average, with the same risk', 'Average badalta hai, par paisa zyada lagta hai. Isi liye chhota loss bada banta hai.': 'The average changes, but more money is at stake. This is how a small loss becomes a big one.',
    'Yeh limit bahut door hai.': 'This limit is very far away.', 'Itne loss ke baad rukna shayad kaam na aaye. Chaahein toh chhoti limit boliye.': 'Stopping after that much may not help you. You can say a smaller limit.',
    'Seekhiye': 'Learn', 'Practice': 'Practise', 'Galtiyan': 'Mistakes',
    'recover mein aur doobta hoon': 'I lose more when I chase', 'Aapka avg': 'Your avg',
  };
  const PARTS = [[/^Rukiye\. (\S+ [CP]E) abhi (₹\S+) loss mein hai\.$/, 'Pause. $1 is down $2 right now.'], [/^Risk badhega: ab (₹\S+) doob sakta hai$/, 'Raise my risk: $1 can be lost now'], [/^Aaj ke (\d+) trade ho chuke hain\. Ab sirf band kar sakte hain\.$/, 'You have made your $1 trades for today. You can only close now.'], [/^Rukiye\. Aaj (\d+) loss ho chuka hai\. (\d+) aur, toh aaj band\.$/, 'Pause. Losses today: $1. After $2 more, you stop for today.'], [/^Rukiye\. Aaj (\d+) loss ho chuka hai\.$/, 'Pause. Losses today: $1.'], [/^(\S+ [CP]E) (\S+) par khareeda, (\S+) par becha\. Kitna gaya\?$/, 'You bought $1 at $2 and sold at $3. How much is gone?'], [/^(₹\S+), aur charges$/, '$1, plus charges'], [/^Bas (₹\S+)$/, 'Only $1'], [/^(\S+) × (\d+) unit = (\S+)$/, '$1 × $2 units = $3'], [/^Vaada baaki (.*)$/, 'Promise due $1'], [/^Sirf exit (.*)$/, 'Exit only $1'], [/^Data ruka hai (.*)$/, 'No data $1'], [/^Lock lag raha (.*)$/, 'Locking $1'], [/^Band (\d.*)$/, 'Closed $1'], [/^Market band (.*)$/, 'Market closed $1'],
    [/^(\S+ [CP]E) khareeda, (\S+) par\.$/, 'Bought $1 at $2.'], [/^(\S+ [CP]E) becha, (\S+) par\. Loss (\S+)\. Aaj (\d+) loss\.$/, 'Sold $1 at $2. Loss $3. Losses today: $4.'], [/^(\S+ [CP]E) becha, (\S+) par\. Fayda (\S+)\. Aaj (\d+) loss\.$/, 'Sold $1 at $2. Gain $3. Losses today: $4.'], [/^Wajah: (.*)$/s, 'Reason: $1'], [/^(\S+ [CP]E) khareedne par fayda kab ho sakta hai\?$/, 'When can buying $1 gain?'], [/^Poora (\S+), aur charges$/, 'All of $1, plus charges'], [/^Aapka vaada: (.*)$/s, 'Your promise: $1'], [/^(\S+) baje aapki limit lag gayi\.$/, 'You hit your limit at $1.']];
  const WORDS = { 'loss wapas laana': 'winning it back', 'pakka lag raha tha': 'it felt certain', 'bas ek aur': 'just one more', 'limit galat lagi': 'the limit felt wrong', 'market ki baat': 'the market', 'kuch aur': 'something else' };
  const english = window.english = text => {
    const t = text.trim(); if (!t) return text;
    let out = EXACT[t];
    if (!out) for (const [from, to] of PARTS) if (from.test(t)) { out = t.replace(from, to); break; }
    if (!out && t.split(', ').every(x => WORDS[x])) out = t.split(', ').map(x => WORDS[x]).join(', ');
    if (!out && / par band/.test(t)) out = t.replace(/(\S+) par band/g, 'stop at $1').replace('Trade ', 'Trades ');
    return out ? text.replace(t, () => out) : text;
  };
  const swap = n => {
    if (n.nodeType === 3) { if (n.parentElement?.closest('#said,.b.me,script,style')) return; const to = english(n.data); if (to !== n.data) n.data = to; return; }
    if (n.nodeType !== 1) return;
    for (const a of ['placeholder', 'aria-label']) if (n.hasAttribute(a)) { const to = english(n.getAttribute(a)); if (to !== n.getAttribute(a)) n.setAttribute(a, to); }
    n.childNodes.forEach(swap);
  };
  document.documentElement.lang = 'en'; swap(document.body);
  new MutationObserver(all => all.forEach(m => m.type !== 'childList' ? swap(m.target) : m.addedNodes.forEach(swap))).observe(document.body, { childList: true, characterData: true, attributes: true, attributeFilter: ['aria-label'], subtree: true });
})();
