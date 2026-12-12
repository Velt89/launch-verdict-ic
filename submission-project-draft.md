# Portal Projects Submission — copy-paste ready (submit after Monday 00:00 UTC weekly reset)

**Category:** Builder / Projects (20–4,000 pts)

**Title:** Launch Verdict — identity-consistency verification app for token launches

**Description:**
Launch Verdict is a complete GenLayer app that answers the question every
launchpad, badge system, and wallet faces: do a token launch's claimed
official website and socials actually vouch for the same contract? Fake-token
impersonation is the oldest scam in crypto, and no deterministic oracle can
judge it — it needs web evidence plus judgment, which is exactly GenLayer's
validator consensus.

Anyone opens the web app, pastes a launch bundle (chain, token contract,
claimed website, claimed socials, deployer wallet), and submits from their
browser wallet. Validators independently fetch the claimed channels and must
agree on five checks: site lists the contract, socials list the contract,
site↔socials cross-link, deployer acknowledged, and no conflicting official
address. The verdict (VERIFIED / MISMATCH / UNVERIFIABLE) and confidence are
derived deterministically from those flags in contract code — the LLM only
judges evidence, it never picks the verdict. Consensus uses a custom
leader/validator that re-fetches and re-derives independently, per the docs'
independent-verification requirement. Fetch failures degrade to
UNVERIFIABLE instead of reverting.

The app is live and usable end-to-end: submit a launch, watch consensus,
browse and look up verdicts read-only with badges, confidence, per-check
flags, and evidence hashes. Four demo verdicts are already onchain,
including Ampleforth AMPL VERIFIED/85. Built from firsthand experience
verifying hundreds of token launches against impersonation scams; designed
so launchpads and wallets can query verdicts onchain before listing or
warning users.

**Live app:** https://velt89.github.io/launch-verdict-ic/ (enable GitHub Pages from docs/ first)
**Repo:** https://github.com/Velt89/launch-verdict-ic
**Contract (Studio testnet 61999):** 0x8937C8805BfF94549D125c3243BC528d27ceBE2E
**Explorer:** https://explorer-studio.genlayer.com/address/0x8937C8805BfF94549D125c3243BC528d27ceBE2E
**Deploy tx:** 0xf245685d3a78408323993ac10be4f300a6d47d5503a963b6c49d9f4d5c8e126c
**Demo evidence:** AMPL VERIFIED/85 tx 0xd11b053177afe311f7639587b01af4463e9930a2acd5a9ecc4a7bcd943e4783a; CAKE UNVERIFIABLE/35; mismatch UNVERIFIABLE/35; dead channels UNVERIFIABLE/0 — all MAJORITY_AGREE, count=4. Local tests 18/18.

**Evidence links for the form:**
- GitHub Repository: https://github.com/Velt89/launch-verdict-ic
- GitHub File (app): https://github.com/Velt89/launch-verdict-ic/blob/main/docs/index.html
- GitHub File (contract): https://github.com/Velt89/launch-verdict-ic/blob/main/contracts/launch_verdict.py
- GenLayer Studio Contract: https://explorer-studio.genlayer.com/address/0x8937C8805BfF94549D125c3243BC528d27ceBE2E

**Screenshot:** app home showing the AMPL VERIFIED/85 card + submit form.

**Notes for stewards:** GenLayer is central — remove the Intelligent
Contract and there is no product. Novel use of nondeterministic web fetch +
LLM judgment with deterministic verdict derivation; equivalence via
independent re-derivation and exact decision-field comparison.
