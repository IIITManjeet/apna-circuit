// Saved checks are locked on this device before they leave it. The database only ever gets the locked text.
// The private code (128 random bits) stays in this browser. With it, the same person can open their checks on another phone.
// AES-256-GCM, a fresh nonce each time, tied to the account, and padded so the length says little.
const vault = (() => {
  const LETTERS = '0123456789ABCDEFGHJKMNPQRSTVWXYZ', text = new TextEncoder(), pad = 512;
  const b64 = b => { let s = ''; for (const x of b) s += String.fromCharCode(x); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
  const bytes = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
  const tidy = c => (c.match(/([0-9a-z]{5}[-\s]*){5}[0-9a-z]/i)?.[0] || c).toUpperCase().replace(/O/g, '0').replace(/[IL]/g, '1').replace(/[^0-9A-Z]/g, '');
  const good = c => c.length === 26 && [...c].every(x => LETTERS.includes(x));
  const show = c => c.match(/.{1,5}/g).join('-');
  const make = () => { let n = 0n, out = ''; for (const x of crypto.getRandomValues(new Uint8Array(16))) n = n << 8n | BigInt(x); for (let i = 0; i < 26; i++) { out = LETTERS[Number(n & 31n)] + out; n >>= 5n; } return out; };
  const key = async (code, who) => crypto.subtle.deriveKey({ name: 'HKDF', hash: 'SHA-256', salt: text.encode('apna-circuit:' + who), info: text.encode('saved checks v1') }, await crypto.subtle.importKey('raw', text.encode(code), 'HKDF', false, ['deriveKey']), { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  async function seal(code, who, thing) {
    const plain = text.encode(JSON.stringify(thing)), full = new Uint8Array(Math.ceil((plain.length + 1) / pad) * pad); full.set(plain); full[plain.length] = 1;      // a 1, then zeros
    const nonce = crypto.getRandomValues(new Uint8Array(12)), locked = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce, additionalData: text.encode(who) }, await key(code, who), full));
    const out = new Uint8Array(12 + locked.length); out.set(nonce); out.set(locked, 12); return 'v1.' + b64(out);
  }
  async function open(code, who, sealed) {                       // throws if the code is wrong or a single bit was changed
    const all = bytes(sealed.slice(3)), full = new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: all.slice(0, 12), additionalData: text.encode(who) }, await key(code, who), all.slice(12)));
    return JSON.parse(new TextDecoder().decode(full.slice(0, full.lastIndexOf(1))));
  }
  // One phone may know several codes, if saving was turned on in two places. The first is used to lock. None is ever overwritten.
  const codes = who => { try { return (localStorage['code:' + who] || '').split(' ').filter(good); } catch { return []; } };
  const add = (who, c) => { try { if (!codes(who).includes(c)) localStorage['code:' + who] = [...codes(who), c].join(' '); return codes(who).includes(c); } catch { return false; } };
  return { make, seal, open, tidy, good, show, codes, add, forget: who => { try { delete localStorage['code:' + who]; } catch { } }, async openAny(who, sealed) { for (const c of codes(who)) { try { return await open(c, who, sealed); } catch { } } return null; } };
})();
if (typeof module !== 'undefined') module.exports = vault;
