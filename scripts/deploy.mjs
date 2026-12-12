// Launch Verdict — Studio testnet deploy + demo submissions.
// DRY RUN by default: prints the exact signing summary and exits.
// Execute only with:  LAUNCH_VERDICT_EXECUTE=1 node scripts/deploy.mjs
// Key: read from CONTRIBUTOR_KEY_FILE (raw hex, 0600) — never printed.
// Faucet: sim_fundAccount 1 test GEN to the agent wallet (no value).
import { readFileSync } from "node:fs";

// genlayer-js already installed in the ethpq tooling tree (ESM-only).
const GLJS =
  process.env.GENLAYER_JS_PATH ||
  `${process.env.HOME}/workspace/genlayer-ethpq/pq-ratchets-tools/node_modules/genlayer-js`;
const { createClient, createAccount } = await import(GLJS + "/dist/index.js").catch(
  () => import(GLJS)
);
const { studionet } = await import(GLJS + "/dist/chains/index.js").catch(() =>
  import(GLJS + "/chains")
);

const AGENT_WALLET = "0x8cFBb37Fe19F7353bf22332d1BC23B21E90B9967";
const RPC = "https://studio.genlayer.com/api";
const code = readFileSync(new URL("../contracts/launch_verdict.py", import.meta.url), "utf8");

const DEMO_CASES = [
  {
    name: "legit-partial (PancakeSwap CAKE, BSC)",
    args: [
      "bsc",
      "0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82",
      "https://developer.pancakeswap.finance/contracts/cake",
      "https://x.com/PancakeSwap",
      // Deployer unknown publicly; bundle uses the CAKE contract itself as
      // placeholder -> deployer_acknowledged expected false.
      "0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82",
    ],
    expect: "site_lists_contract=true; VERIFIED/85 or UNVERIFIABLE/55 depending on X fetch",
  },
  {
    name: "mismatch (CAKE channels, wrong token contract)",
    args: [
      "bsc",
      "0x1111111111111111111111111111111111111111",
      "https://developer.pancakeswap.finance/contracts/cake",
      "https://x.com/PancakeSwap",
      "0x2222222222222222222222222222222222222222",
    ],
    expect: "MISMATCH (conflicting official address) or UNVERIFIABLE",
  },
  {
    name: "unverifiable (dead channels)",
    args: [
      "bsc",
      "0x3333333333333333333333333333333333333333",
      "https://this-launch-does-not-exist-12345.example",
      "https://x.com/thishandle_doesnotexist12345",
      "0x4444444444444444444444444444444444444444",
    ],
    expect: "UNVERIFIABLE/0",
  },
];

console.log("SIGNING SUMMARY (Studio testnet, chain 61999, RPC " + RPC + ")");
console.log("  from:        " + AGENT_WALLET + " (agent wallet, faucet test GEN, no real value)");
console.log("  tx 1:        sim_fundAccount 1 test GEN (faucet, unsigned RPC)");
console.log("  tx 2:        deploy LaunchVerdict (" + code.length + " bytes Python IC)");
for (const [i, c] of DEMO_CASES.entries())
  console.log(`  tx ${i + 3}:        submit_launch — ${c.name}; expect ${c.expect}`);
console.log("  tx 6-8:      get_verdict views (unsigned reads)");

if (process.env.LAUNCH_VERDICT_EXECUTE !== "1") {
  console.log("\nDRY RUN — set LAUNCH_VERDICT_EXECUTE=1 and CONTRIBUTOR_KEY_FILE to execute.");
  process.exit(0);
}

const keyFile = process.env.CONTRIBUTOR_KEY_FILE;
if (!keyFile) throw new Error("CONTRIBUTOR_KEY_FILE not set");
const privateKey = readFileSync(keyFile, "utf8").trim();
const account = createAccount(privateKey);
if (account.address.toLowerCase() !== AGENT_WALLET.toLowerCase())
  throw new Error("key does not match agent wallet " + AGENT_WALLET);

await fetch(RPC, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    jsonrpc: "2.0", id: 1, method: "sim_fundAccount",
    params: [AGENT_WALLET, "1000000000000000000"],
  }),
});

const client = createClient({ chain: studionet, account });
const deployFees = await client.estimateTransactionFees({});
console.log("deploy feeValue (wei):", deployFees.feeValue.toString());
const deployHash = await client.deployContract({ code, args: [], fees: deployFees });
console.log("deploy tx:", deployHash);
const receipt = await client.waitForTransactionReceipt({ hash: deployHash });
const address = receipt.data?.contract_address || receipt.contractAddress;
console.log("contract address:", address);
console.log("deploy status:", receipt.status, receipt.resultName || receipt.result_name || "", JSON.stringify(receipt.data||{}).slice(0,300));
try { console.log("pre-demo count:", await client.readContract({ address, functionName: "get_count", args: [] })); }
catch(e){ console.error("DEPLOY VERIFY FAILED:", e.shortMessage||e.message); process.exit(2); }

for (const c of DEMO_CASES) {
  const fees = await client.estimateTransactionFees({});
  const hash = await client.writeContract({
    address, functionName: "submit_launch", args: c.args, value: 0n, fees,
  });
  console.log(c.name, "tx:", hash);
  const r = await client.waitForTransactionReceipt({ hash });
  console.log(c.name, "status:", r.status, r.resultName || r.result_name || "");
  const verdict = await client.readContract({
    address, functionName: "get_verdict", args: [c.args[0], c.args[1]],
  });
  console.log(c.name, "verdict:", verdict);
}
console.log("count:", await client.readContract({ address, functionName: "get_count", args: [] }));
