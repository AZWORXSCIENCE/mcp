# Mission 11 mcp bounded local candidate

Founder authorized implementation and conditional merge/draft activation on 2026-12-18. **Candidate only; reserved until all approved gates pass.** No public deployment, release or license grant. L0 / NOASSERTION. Scientific review pending; rights deferred; security review not complete.

Uses the exact Mission 10 Knowledge Graph and Agents revisions via trusted local checkouts (see workflow). No copies of the producer runtime, live agent invocation, subscriptions, network clients, arbitrary paths, computation or data mutation. The adapter verifies producer code/schema blob identities and the graph's immutable snapshot digest; hashes do not authenticate owners. The synthetic run summary was generated offline using the deterministic Mission 10 Agents test fixture, invoking only synthetic validation and benchmarks records; the actual producer statuses FAIL and FAILED_CORRECTNESS_GATE remain distinct from the workflow COMPLETED. The API/MCP runtime never imports agent.py.

## Reproduce

From this candidate directory, install the pinned requirements in an isolated environment. Set KG_ROOT and AGENTS_ROOT to the candidate/mission10 directories of explicitly checked-out pinned repositories. Run python -B -m unittest -v.

16 local test methods passed using Python 3.12.16 and jsonschema 4.26.0. These verify a controlled subset of the approved case inventory; not evidence of full official specification conformance or independent security review. CI status is determined on the PR. The original Gemini research materials are not copied into the repo because rights verification was deferred.

## Security boundary

Trusted local callers/checkouts only. Request/response caps, fixed allowlists, strict input validation, pinned sources, bounded producer graph and sanitized errors. Deadline/cancellation suppress late result on the controlled query path; not a preemptive CPU kill or OS sandbox. No authentication, external listener or production readiness. Neither transport imports the other's runtime. See research-audit.json for outstanding gates.

MCP: 2026-07-28 stateless controlled stdio candidate. Invoke python -B mcp_server.py KG_ROOT AGENTS_ROOT only with trusted local checkouts. Controlled raw JSON-RPC client tests pass; official SDK oracle requires the version matching the 2026-07-28 protocol (installed SDK 1.29.0 is older). No independent SDK interoperability certification yet. See https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning and https://go.sdk.modelcontextprotocol.io/protocol/.
