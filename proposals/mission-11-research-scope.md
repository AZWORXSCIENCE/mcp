# Mission 11 — Model Context Protocol (MCP) research scope

Status: **reserved / research-only preparation / proposal**. Founder authorized preparation documentation and merge after verification on 2026-12-18. No implementation, activation, release, public service or license grant. [Central plan](https://github.com/AZWORXSCIENCE/science/blob/main/proposals/mission-11-plan.md) · [Pinned inventory and acceptance gates](https://github.com/AZWORXSCIENCE/science/blob/main/proposals/mission-11-preparation.json).

## Scope and proposed contract boundaries

Research a local, read-only MCP knowledge gateway for approved educational metadata. Evaluate the current authoritative MCP specification and official SDK documentation; identify exact spec/SDK versions, negotiated capabilities, supported protocol lifecycle, transport and message limits. No assumption about current protocol version or server certification is made in this preparation. Start with a local stdio pilot and mocked/controlled clients; no remote transport, public listener, network fetch, authentication integration, LLM provider or actual autonomous agent execution. Distinguish protocol errors, application errors and producer statuses using the selected specification; verify official semantics before proposing wire formats.

Proposed initial surface (names/URI patterns are proposals, not implemented):
- Resource list/read: a fixed approved catalog of snapshot metadata and one or more explicit synthetic agent-record summaries. Resource identifiers are opaque exact allowlist entries, not filesystem paths, network URLs or dynamically resolved templates.
- Tool `graph.query`: read-only typed request mapped to the existing knowledge-graph.query-spec.v0.1 contract; enforce the pinned snapshot identity, the four existing operations and producer bounds. Return validated structured query result without modifying producer status, provenance, truncation, or scientific limitations.
- Optional read-only synthetic run summary access is limited to an allowlisted pre-generated fixture, never a launch/rerun/approval endpoint, and no exposure of confidential or arbitrary logs.
- Advertise only the capabilities actually supported. No prompts capability is needed for the pilot; no arbitrary tools, file access, shell, URLs, arbitrary code, model calls, registries to auto-load, approval actions, live simulation or mutation. Any future bounded computation requires a separate reviewed decision.

Proposed contract artifacts (v0.1, not approved): MCP capability/catalog record (exact protocol version and supported list/read/query surface, typed identifiers and bounds), graph-query tool input/output mapping (reuse exact source spec/result schemas, not copied status vocabulary), and resource read/error mapping (approved resource descriptor, projection and provenance; protocol error versus typed domain outcome). Compare official SDK versus minimal local approach; recommend lowest complexity compatible with the chosen specification. Document lifecycle, message framing, protocol cancellation and graceful close according to the verified version; synthetic cancellation/deadline tests only. No real secrets.

Use metadata approved for the draft; no new scientific claims, document rights clearance, dataset redistribution or unreviewed learning content. The Mission 10 graph uses a pinned 96-node/188-edge structural baseline; the interoperability fixture has dummy source identity and must be identified as synthetic. Do not misrepresent a hash as authentication or the synthetic Agents approval as actual authorization.

## Proposed acceptance cases (all NOT_RUN)

- MCP-01: Pinned protocol version and lifecycle/capabilities negotiation with a controlled client.
- MCP-02: Only explicit read-only resources/tools are advertised; no unsupported capabilities.
- MCP-03: Resource list deterministic and discoverable without arbitrary content.
- MCP-04: Known fixed resource read with version and provenance.
- MCP-05: Unknown resource rejected; no arbitrary path or URL resolution.
- MCP-06: Valid get_node query is mapped to the pinned producer query contract.
- MCP-07: Prerequisites/dependents/learning_order mapping preserves producer semantics.
- MCP-08: OK_EMPTY and UNKNOWN_CONCEPT remain distinguishable.
- MCP-09: Truncation and provenance retained without silent transformation.
- MCP-10: Wrong snapshot identity and incompatible schema version rejected.
- MCP-11: Malformed JSON/duplicate keys/oversize or invalid request rejected according to chosen spec.
- MCP-12: Undeclared tool, mutation and execution capability rejected.
- MCP-13: Untrusted resource/tool text remains data, never changes allowed capabilities.
- MCP-14: Input/output/depth/request limits, finite deadline and cancellation verified using controlled fixtures.
- MCP-15: Sanitized error mapping and no secret/raw trace exposure.
- MCP-16: Local transport smoke, deterministic fixture parity with API and clean shutdown.

These are future test designs, not execution evidence. Each later research case should specify fixture, independent oracle/invariant, expected status, relevant contract and execution evidence. Security review must explicitly separate local pilot threat model, actual tests and residual limitations.

## Expected research handoff

Nine separate artifacts: `RESEARCH_REPORT.md`, `REUSE_MATRIX.json`, `CONTRACT_PROPOSAL.json`, `ACCEPTANCE_CASES.json`, `RISK_REGISTER.md`, `SOURCE_REGISTRY.json`, `REFERENCES.bib`, `IMPLEMENTATION_HANDOFF.md`, `MANIFEST.json`. Use original technical explanations, authoritative source locators, exact spec/SDK version and source access evidence; show proposed valid/invalid contract examples and risks. Preserve the historical 16 disciplinary manifest pins and prior Mission 09/10 status. No independent scientific or rights review claimed. The founder will request Gemini prompts later; no prompt or research material is included in this preparation. Subsequent implementation and draft activation require separate recorded approval.
