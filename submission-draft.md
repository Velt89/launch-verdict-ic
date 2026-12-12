# Portal Builder Submission — copy-paste ready

**Category:** Builders / Intelligent Contract

**Title:** Launch Verdict — identity-consistency verification for token launches

**Description:**
Launch Verdict is an Intelligent Contract that checks whether a token
launch's claimed official website and socials actually vouch for the same
contract — the exact judgment needed to catch fake-token impersonation,
which no deterministic oracle can make. Anyone submits a launch bundle
(chain, token contract, website, socials, deployer wallet); validators
independently fetch the claimed channels and reach consensus on five
checks (site lists contract, socials list contract, site↔socials
cross-link, deployer acknowledged, conflicting official address). The
verdict (VERIFIED / MISMATCH / UNVERIFIABLE) and confidence are derived
deterministically from the flags in contract code — the LLM only judges
evidence, it never picks the verdict. Consensus uses a custom
leader/validator that re-fetches and re-derives independently, per the
docs' independent-verification requirement. Verdicts are stored onchain
and queryable by launchpads, badge systems, and wallets. Built from
firsthand experience verifying hundreds of token launches against
impersonation scams.

**Repo:** https://github.com/Velt89/launch-verdict-ic 

**Contract address (Studio testnet 61999):** 0x8937C8805BfF94549D125c3243BC528d27ceBE2E
**Deploy tx:** 0xf245685d3a78408323993ac10be4f300a6d47d5503a963b6c49d9f4d5c8e126c
**Demo verdicts:** Ampleforth AMPL legit VERIFIED/85 (0xd11b053177afe311f7639587b01af4463e9930a2acd5a9ecc4a7bcd943e4783a; site+socials list contract, cross-linked), CAKE legit-partial UNVERIFIABLE/35 (0x02ebe1684c34ae512d19ec30a05a4ebdf92ea2fab3b684ac7e3bea866bdac973), mismatch UNVERIFIABLE/35 (0xf5e8ccca659112d2012c84f6c94ac277f9e760918fbf8a00d8f80798060d1d27), dead channels UNVERIFIABLE/0 (0xe49f1606445b4c6df704ce3eeb1c4864d24e439382b24679b5cbb071b6faf252); all MAJORITY_AGREE

**Evidence to attach:** repo link, deploy tx, demo verdict screenshots /
explorer links, local test output (18/18).

**Notes for stewards:** novel use of nondeterministic web fetch + LLM
judgment with deterministic verdict derivation; equivalence via independent
re-derivation and exact decision-field comparison; fetch failures degrade
to UNVERIFIABLE instead of reverting.

**Screenshot:** attach a screenshot of the VERIFIED AMPL verdict read (get_verdict) or the Studio explorer page for the demo tx above.
