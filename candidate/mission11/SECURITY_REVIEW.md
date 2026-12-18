# Mission 11 mcp bounded-pilot security review

AI-assisted engineering review, 2026-12-18. This is a controlled local threat-model review, not an independent audit or production certification. Scope: trusted local operator and immutable pinned producer checkouts, inert JSON and synthetic records only. No real agent runtime or shell/network/tool execution. No public listener, auth, user data, credentials or writes.

## Findings and evidence
- Exact producer graph code/schema/pin identities and snapshot SHA-256 checked at initialization; Agents synthetic fixture blob checked; static offline run projection raw SHA-256 pinned. No untrusted filesystem paths accepted; exact identifiers only. Hashes are integrity, not authentication.
- 16 inventory tests plus 3 supplemental local tests ran successfully (Python 3.12.16, jsonschema 4.26.0). Negative paths cover unknown IDs, mutation attempts, malformed requests, mismatched snapshots, size and depth limits, errors and source provenance. Controlled late query response is suppressed after deadline; no real OS-level process termination is claimed.
- Controlled stdio reader cancellation while worker is in flight suppresses response; inert text cannot add capabilities; socket creation guard; current protocol rejects removed legacy ping. Official SDK 2.3.0 probe succeeded in prior exact candidate CI.
- Shared cross-lane comparison preserves original four observable graph outcome classes and immutable metadata for three synthetic summaries, with identical producer adapter bytes. The original producer's domain semantics remain unchanged.

## Residual risks / limits
No authentication, hostile-client isolation, operating-system resource sandbox, hard CPU preemption, production security certification, real physical experiments or real autonomous AI. In-process API clients are trusted; no general HTTP server, slow-client handling or network binding. Stdio controlled client must drain output; no guarantee for hostile blocked pipes. No agent run approval/invocation. Independent scientific review and rights verification remain pending/deferred. Supply-chain review limited to pinned producer identities, dependency versions and CI evidence, not a full vulnerability audit.

## Decision
Local-only candidate has evidence supporting the bounded-pilot controls. This engineering review does not grant activation; final central cross-lane/CI and founder decision required. Keep all public exposure prohibited. L0 / NOASSERTION.
