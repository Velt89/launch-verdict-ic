"""Local unit tests for Launch Verdict pure logic (mocked fetch/prompt).

Run: python3 tests/test_launch_verdict.py
Stubs the `genlayer` module so the contract file imports off-chain.
"""
import json
import sys
import types

# --- stub genlayer SDK -------------------------------------------------------
gl_stub = types.ModuleType("genlayer")


class _Contract:
    pass


class _Public:
    def view(self, fn):
        return fn

    def write(self, fn):
        return fn


class _GL:
    Contract = _Contract
    public = _Public()


gl_stub.gl = _GL()
gl_stub.TreeMap = dict
gl_stub.DynArray = list
gl_stub.Address = str
gl_stub.u256 = int
gl_stub.u32 = int
gl_stub.allow_storage = lambda c: c
sys.modules["genlayer"] = gl_stub

sys.path.insert(0, "contracts")
import launch_verdict as lv  # noqa: E402

TOKEN = "0x1111111111111111111111111111111111111111"
DEPLOYER = "0x2222222222222222222222222222222222222222"
BUNDLE = {
    "chain": "bsc",
    "token_contract": TOKEN,
    "website": "https://example-token.xyz",
    "socials": ["https://x.com/exampletoken", "https://t.me/exampletoken"],
    "deployer_wallet": DEPLOYER,
}

failures = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        failures.append(name)


def prompt_returning(obj):
    return lambda p: json.dumps(obj)


# 1. Legit launch: everything vouches for everything.
site = ("<html>Official contract: %s Deployer/team wallet: %s "
        "Follow us https://x.com/exampletoken</html>" % (TOKEN, DEPLOYER)) + " padding" * 10
social = ("Pinned: contract %s official site example-token.xyz" % TOKEN) + " padding" * 10
fetch = lambda url: site if "example-token" in url else social
res = lv.assess(BUNDLE, fetch, prompt_returning(
    {"cross_linked": True, "deployer_acknowledged": True, "conflicting_contract": False}))
v, c = lv.derive_verdict(res["flags"], res["site_reachable"], res["socials_reachable"])
check("legit -> VERIFIED/95", (v, c) == ("VERIFIED", 95))
check("legit flags all true", all(res["flags"][k] for k in lv.FLAG_KEYS[:4])
      and not res["flags"]["conflicting_contract"])

# 2. Verified without deployer ack -> 85.
res2 = lv.assess(BUNDLE, fetch, prompt_returning(
    {"cross_linked": True, "deployer_acknowledged": False, "conflicting_contract": False}))
check("verified no-ack -> 85", lv.derive_verdict(
    res2["flags"], True, True) == ("VERIFIED", 85))

# 3. Mismatch: pages reachable, vouch for nothing.
fetch3 = lambda url: "<html>Welcome to our project, coming soon!</html>" + " padding" * 10
res3 = lv.assess(BUNDLE, fetch3, prompt_returning(
    {"cross_linked": False, "deployer_acknowledged": False, "conflicting_contract": False}))
check("silent pages -> MISMATCH/80", lv.derive_verdict(
    res3["flags"], res3["site_reachable"], res3["socials_reachable"]) == ("MISMATCH", 80))

# 4. Conflicting contract presented as official -> MISMATCH/90 even if listed.
res4 = lv.assess(BUNDLE, fetch, prompt_returning(
    {"cross_linked": True, "deployer_acknowledged": True, "conflicting_contract": True}))
check("conflict -> MISMATCH/90", lv.derive_verdict(
    res4["flags"], True, True) == ("MISMATCH", 90))

# 5. Unverifiable: everything unreachable; prompt must not be needed.
def boom(url):
    raise RuntimeError("fetch failed")
res5 = lv.assess(BUNDLE, boom, prompt_returning(
    {"cross_linked": True, "deployer_acknowledged": True, "conflicting_contract": False}))
check("unreachable -> UNVERIFIABLE/0", lv.derive_verdict(
    res5["flags"], res5["site_reachable"], res5["socials_reachable"]) == ("UNVERIFIABLE", 0))
check("unreachable flags cleared", not any(res5["flags"].values()))

# 6. LLM cannot invent deployer presence.
site6 = ("Official contract: %s https://x.com/exampletoken" % TOKEN) + " padding" * 10
fetch6 = lambda url: site6 if "example-token" in url else social
res6 = lv.assess(BUNDLE, fetch6, prompt_returning(
    {"cross_linked": True, "deployer_acknowledged": True, "conflicting_contract": False}))
check("deployer ack requires presence", res6["flags"]["deployer_acknowledged"] is False)

# 7. Partial evidence -> UNVERIFIABLE/55 (site lists contract only + cross-link).
fetch7 = lambda url: site6 if "example-token" in url else ("hello world" + " padding" * 10)
res7 = lv.assess(BUNDLE, fetch7, prompt_returning(
    {"cross_linked": True, "deployer_acknowledged": False, "conflicting_contract": False}))
check("partial -> UNVERIFIABLE/55", lv.derive_verdict(
    res7["flags"], res7["site_reachable"], res7["socials_reachable"]) == ("UNVERIFIABLE", 55))

# 8. LLM output robustness: markdown fences, junk, dict passthrough.
check("parse fenced json", lv.parse_llm_json('```json\n{"a": 1}\n```') == {"a": 1})
check("parse junk -> {}", lv.parse_llm_json("no json here") == {})
check("parse dict passthrough", lv.parse_llm_json({"a": 1}) == {"a": 1})
check("normalize string bools", lv.normalize_flags(
    {"cross_linked": "true", "conflicting_contract": "yes"})["cross_linked"] is True)

# 9. Input validation helpers.
check("address ok", lv.is_address(TOKEN))
check("address bad", not lv.is_address("0x123") and not lv.is_address("hello"))
check("url ok/bad", lv.is_http_url("https://x.com/a") and not lv.is_http_url("ftp://x"))
check("token_key", lv.token_key("BSC", TOKEN.upper().replace("X", "x")) == "bsc:" + TOKEN)

# 10. Decision fields exclude evidence_hash (validator convergence).
d = lv.decision_fields(res)
check("decision fields shape", set(d) == {"flags", "site_reachable", "socials_reachable"})

print("\n%d failures" % len(failures))
sys.exit(1 if failures else 0)
