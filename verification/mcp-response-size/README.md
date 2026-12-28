# MCP response-size telemetry: synthetic-only audit prototype

Exact Agent Ops main reviewed: 3881e4dda8e16dbbb170b177ffebbab5d755b4e4, tree e4f39a7125197bfd407186b39deb32a1a75df267. No production code or repo modifications. Active #151 remains disjoint. Proposed L3 follow-up (privacy and metrics correctness); this scratch candidate is a bounded model, not an implemented integration.

## Primary sources
- https://vercel.com/changelog/mcp-observability-now-shows-response-sizes (23 Dec 2026): mcp-handler 2.6.0+, `vercel.rpc.response.size`, CLI `vercel.rpc.response_size_bytes` and `vercel.rpc.request_size_bytes`.
- https://github.com/vercel-labs/mcp-handler/blob/main/docs/OBSERVABILITY.md#L81-L82 (reviewed blob 334eea156783ca62fc6e50fde8f338aab2c1b999): compact serialized UTF-8 JSON-RPC message size, absent on notifications and connection closed before response; progress notifications not included. Not literal compressed transport wire size or model token count.
- https://github.com/openai/codex/blob/966b4b198f0ab6743ef3b98460abec5cd198d910/codex-rs/core/src/mcp_tool_call/telemetry.rs#L12-L14 (blob 2407795924225cc154aa02affa65d23ea56c7795): count/duration/error only; verified compatible response-size telemetry NOT established.

## Model/controls
Typed scalar-only projection admits the explicitly proposed two distinct measurement domains (reported compact JSON-RPC bytes, synthetic UTF-8 sample bytes), with null/undefined unknown not zero, strict nonnegative safe integer counts. Unverified kinds reject; no raw response, names, tool/session/trace IDs, or token fields retained. Aggregate exact integer totals as decimal strings and nearest-rank P50/P95 on known values, separate domains; unknown and invalid counts remain distinct. No replay dedup claim: all fixture inputs are unique by construction, and actual ingestion requires separately approved source/provenance. Fixtures are literal expected outcomes, not derived from candidate. JS source mutants test coercion, bounds, unknown->0, source ambiguity, privacy leakage, mixed measurement domains, aggregation and percentile rank. Initial aggregate unsafe-sum mutant survived a symmetric even sum; odd MAX_SAFE+2 witness distinguishes it (9007199254740993 expected vs 9007199254740992 when using Number).

## Commands (offline)
From this scratch directory with installed Node/Python, run:
    node check-mcp-size.cjs
    python -I -B check-mcp-size.py
    python -I -B -O check-mcp-size.py
Expected normal JS: 45 scalar worlds, 8 known, FP/FN/wrong=0, scalar mutants 7, Unicode 8, aggregate batches 6, aggregate mutants 5. Expected Python: 42 worlds (no JS undefined), 8 known, zero mismatches, 6 aggregate batches, 8 Unicode literals; optimized run refuses with exit 1. Both retain no actual content or provider connection.
The initial in-memory JS and native Python stdin checks passed; native script includes explicit optimized refusal for this rerunnable delivery. Final execution output recorded separately in receipt.

Limits: no MCP/Codex/Vercel actual telemetry, live requests, runtime collector, package install, user input, tokens/cost/billing inference, CI, scan, deployment or production changes. No claim that this hypothetical metric is supported by Codex or that Vercel provider values are authenticated. Any future actual connector must be approved and verified separately. No raw payload fixture retained; only invented scalar and short generic Unicode known answers.
