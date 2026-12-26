"""Saved checks are locked before they leave the device."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="needs node")


def js(code):
    out = subprocess.run([NODE, "-e", f"globalThis.localStorage={{}};const v=require({json.dumps(str(ROOT / 'apna_circuit/static/vault.js'))});(async()=>{{{code}}})().then(x=>console.log(JSON.stringify(x))).catch(e=>console.log(JSON.stringify('THREW '+e.name)))"], capture_output=True, text=True)
    assert out.stdout, out.stderr
    return json.loads(out.stdout)


def test_what_is_locked_opens_again_in_any_language():
    assert js("const c=v.make(),x={message:'पैसा भेजो 🙏 தமிழ் '+'x'.repeat(1900),level:'stop',signs:[{sign:'sure',words:'पक्का'}]};const s=await v.seal(c,'me',x);return [JSON.stringify(await v.open(c,'me',s))===JSON.stringify(x), /^v1\\.[A-Za-z0-9_-]+$/.test(s), s.length<16000]") == [True, True, True]


@pytest.mark.parametrize("break_it", ["await v.open(v.make(),'me',s)", "await v.open(c,'someone else',s)", "await v.open(c,'me',s.slice(0,60)+(s[60]==='A'?'B':'A')+s.slice(61))"])
def test_a_wrong_code_another_account_or_one_changed_letter_opens_nothing(break_it):
    assert js(f"const c=v.make(),s=await v.seal(c,'me',{{a:1}});return {break_it}") == "THREW OperationError"


def test_the_same_check_never_looks_the_same_and_its_length_says_little():
    assert js("const c=v.make(),a=await v.seal(c,'me',{m:'hi'}),b=await v.seal(c,'me',{m:'hi'}),d=await v.seal(c,'me',{m:'hi there, this one is a good deal longer'});return [a!==b,a.length===d.length,a.includes('hi there')]") == [True, True, False]


def test_codes_are_long_random_and_forgiving_to_type():
    out = js("const s=new Set(Array.from({length:500},v.make)),c=v.make();return [s.size,[...s].every(v.good),v.tidy(v.show(c).toLowerCase())===c,v.tidy('o0-iL1'),v.good('ABC')]")
    assert out == [500, True, True, "00111", False]


def test_only_locked_text_is_sent():
    code = (ROOT / "apna_circuit/static/account.js").read_text("utf-8")
    assert code.count("from('checks').insert(") == 2 and code.count("insert({ message, level: 'sealed', signs: []") == 2
    assert "vault" not in (ROOT / "apna_circuit/web.py").read_text("utf-8")
