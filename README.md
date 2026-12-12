# Launch Verdict — GenLayer Intelligent Contract

**Does this token's official website and socials actually vouch for this
contract — or is someone impersonating the launch?**

Launch Verdict is an identity-consistency oracle for token launches. Anyone
submits a claimed launch identity bundle; GenLayer validators independently
fetch the claimed official channels and reach consensus on whether they
vouch for the same launch. The verdict is stored onchain for launchpads,
badge systems, wallets, and communities to query.

## The problem

Fake-token impersonation is the cheapest scam in crypto: copy a project's
branding, register a lookalike domain and socials, deploy a token, and let
victims find the wrong contract address. Deterministic oracles cannot judge
"do these web pages belong to the same team as this contract?" — that needs
web access plus judgment, which is exactly what Intelligent Contracts add.

## How it works

`submit_launch(chain, token_contract, website, socials_csv, deployer_wallet)`
triggers a validator assessment of five checks:

| Flag | Meaning | How checked |
|---|---|---|
| `site_lists_contract` | Official site mentions the contract address | Deterministic substring over fetched HTML |
| `socials_list_contract` | A claimed social mentions the contract address | Deterministic substring |
| `cross_linked` | Site and socials reference each other | LLM judgment over fetched evidence |
| `deployer_acknowledged` | Deployer wallet presented as official/team | LLM judgment, gated on deterministic presence |
| `conflicting_contract` | A *different* address is presented as official | LLM judgment |

The verdict is derived **deterministically in contract code** from the flags
(the model never picks the verdict):

- **VERIFIED** (85–95 confidence): site + socials list the contract and
  cross-link each other; deployer acknowledgment raises confidence.
- **MISMATCH** (80–90): a conflicting official address is presented, or the
  claimed channels are reachable but vouch for nothing in the bundle.
- **UNVERIFIABLE** (0–55): evidence unreachable or only partial. Fetch
  failures never revert — they yield UNVERIFIABLE.

## Equivalence approach

Custom leader/validator via `gl.vm.run_nondet`, following the docs'
independent-verification requirement: the validator **re-fetches and
re-derives everything** and compares the decision fields (five flags +
reachability) exactly. The evidence hash is stored but not compared, since
page bytes legitimately differ between fetches. The LLM prompt demands
strict JSON with exactly three boolean fields, treats fetched content as
untrusted data (prompt-injection boundary), and the deployer-acknowledgment
flag is additionally gated on deterministic address presence so the model
cannot invent it.

## Usage

```python
# write
submit_launch(
    chain="bsc",
    token_contract="0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82",
    website="https://developer.pancakeswap.finance/contracts/cake",
    socials_csv="https://x.com/PancakeSwap",
    deployer_wallet="0x...",
) -> "bsc:0x0e09..."   # token_key

# views
get_verdict(chain, token_contract) -> JSON record or ""
list_recent(limit)                 -> JSON array, newest first
get_count()                        -> u256
```

Verdict record: `verdict`, `confidence`, per-check `flags`,
`site_reachable` / `socials_reachable`, `evidence_hash` (sha256 of fetched
evidence), `submitter`, `submitted_at`, and the full claimed bundle.
Re-submitting the same chain+contract refreshes its verdict.

## Development

- Contract: `contracts/launch_verdict.py` (Python IC, py-genlayer)
- Local tests (mocked fetch/prompt, no chain needed):
  `python3 tests/test_launch_verdict.py` — 18 checks covering legit,
  mismatch, conflicting-contract, unverifiable, partial-evidence, and
  LLM-output-robustness cases.
- Deploy to Studio testnet (chain 61999): `node scripts/deploy.mjs`
  prints a dry-run signing summary; set `LAUNCH_VERDICT_EXECUTE=1` and
  `CONTRIBUTOR_KEY_FILE` (raw hex key file) to execute deploy + three demo
  submissions (legit-partial, mismatch, unverifiable).

## Test evidence

- [ ] Studio deploy tx: _pending_
- [x] Demo verdicts (legit VERIFIED / mismatch / unverifiable): onchain, see Deployed section
- [x] Local unit tests: 18/18 pass

## Limitations

- Social platforms that block unauthenticated fetching (login walls) reduce
  evidence; the verdict degrades to UNVERIFIABLE rather than guessing.
- A verdict is only as fresh as its last submission; channels can change.
- Identity consistency is necessary, not sufficient, for safety: a VERIFIED
  launch can still be a bad investment or a rug by the real team.

## License

MIT

## Deployed (Studio testnet, chain 61999)

- Contract: `0x8937C8805BfF94549D125c3243BC528d27ceBE2E`
- Deploy tx: `0xf245685d3a78408323993ac10be4f300a6d47d5503a963b6c49d9f4d5c8e126c` (MAJORITY_AGREE)
- Demo verdicts (all MAJORITY_AGREE, read back onchain, count=4):
  - Ampleforth AMPL legit: `VERIFIED/85` — tx `0xd11b053177afe311f7639587b01af4463e9930a2acd5a9ecc4a7bcd943e4783a` (site ampleforth.org/get-ampl/ lists AMPL contract; official GitHub README lists it and links the site; flags site/socials/cross-linked true, deployer_acknowledged false — deployer field used the token address as a disclosed placeholder, as in the CAKE demo)
  - PancakeSwap CAKE legit-partial: `UNVERIFIABLE/35` — tx `0x02ebe1684c34ae512d19ec30a05a4ebdf92ea2fab3b684ac7e3bea866bdac973` (site reachable but contract string absent from rendered HTML; X unreachable to validators)
  - Mismatch (wrong contract, real channels): `UNVERIFIABLE/35` — tx `0xf5e8ccca659112d2012c84f6c94ac277f9e760918fbf8a00d8f80798060d1d27`
  - Dead channels: `UNVERIFIABLE/0` — tx `0xe49f1606445b4c6df704ce3eeb1c4864d24e439382b24679b5cbb071b6faf252`
- Known limitation: JS-rendered docs pages may not expose the contract string to the fetch; a text-mode/docs-API fetch path is the next improvement.

## Web app

`docs/index.html` — single-page static app (no backend), GenLayer is the
central workflow:

- **Verify a launch**: submit a claimed identity bundle from a browser
  wallet (MetaMask-style injected provider; auto switch/add GenLayer
  Studio chain 61999) → `submit_launch` via genlayer-js, waits for
  validator consensus, shows the verdict.
- **Look up / browse verdicts**: read-only `get_verdict` / `list_recent`
  / `get_count`, no wallet needed; verdict badge (VERIFIED / MISMATCH /
  UNVERIFIABLE), confidence bar, per-check flags, evidence hash,
  submitter and timestamp. The four demo verdicts load live as examples.

Run locally: `python3 -m http.server --directory docs` then open
http://localhost:8000. Deploy: GitHub Pages from `docs/` on `main`
(Settings → Pages → Deploy from branch → `main` / `/docs`) gives
https://velt89.github.io/launch-verdict-ic/.

Screenshots: TODO — app home with AMPL VERIFIED card; submit form;
consensus result. (Placeholders for Portal Projects submission.)
