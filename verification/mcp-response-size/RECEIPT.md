# Final native execution receipt
Date: 2026-12-28 local Vietnam time.
Exact audit source: Agent Ops main 3881e4dda8e16dbbb170b177ffebbab5d755b4e4 tree e4f39a7125197bfd407186b39deb32a1a75df267.
Native Windows, Node v26.13.0, Python 3.12.0. Executed only these locally generated synthetic scripts.
Commands run from this scratch directory:

node .\check-mcp-size.cjs
{"syntheticOnly":true,"scalarWorlds":45,"known":8,"fp":0,"fn":0,"wrong":0,"scalarMutants":7,"unicodeCases":8,"loneSurrogateRefused":true,"aggregateBatches":6,"aggregateMutants":5,"providerCalls":0}
node_exit=0

python -I -B .\check-mcp-size.py
{"synthetic_scalar_worlds": 42, "exact_mismatches": 0, "known": 8, "aggregate_batches": 6, "utf8_literal_cases": 8, "lone_surrogate_refused": true, "actual_provider_calls": 0, "filesystem_writes": 0}
python_exit=0

python -I -B -O .\check-mcp-size.py
Verification requires assertions (no -O)
optimized_exit=1

SHA-256:
7AC5EC491DE320F60FB6E86AF77CE2D08574B92D3DBCAA6FA7AFD901D49AC3CF  check-mcp-size.cjs
252125859CCCCF7DE4E54751977C4D272AE50A8CB075932FD0C568C21658F86E  check-mcp-size.py
2CE9E1AC88A211A4F1E53B87101C6219F31FA10F5F57A88C055539E2309E36D8  README.md

These are bounded synthetic model checks, not production integration proof. No source checkout edits, repository changes, actual MCP/Codex/Vercel telemetry calls, network transport tests, token or billing attribution, CI, scan or deployment. Native test scripts did not write files; only the authorized scratch package was created by the surrounding task. No raw user or provider data used or retained.
