# SecureRAG Security Notes

## Threats considered

- Malicious file names, extensions, oversized uploads, malformed PDFs and binary data disguised as text.
- Prompt-injection-like instructions embedded in uploaded documents or submitted as user queries.
- Common secrets and personal identifiers appearing in document text or questions.
- Cross-workspace document retrieval caused by UI-only filtering or stale vector metadata.
- Accidental leakage of source text or secret values through audit logs.
- Remote inference endpoints receiving local document content.

## Controls

| Threat | Implemented mitigation | Remaining risk |
| --- | --- | --- |
| File abuse | Extension, PDF signature, UTF-8, size and page-count checks; safe display names | Parser vulnerabilities remain possible; keep PyMuPDF updated and process untrusted files cautiously |
| Prompt injection | Regex scan, suspicious query blocking, context separation, explicit trust-boundary system prompt | Heuristics miss variants; model may still follow malicious content |
| Sensitive data | Configurable allow/redact/block, category-based redaction | Pattern coverage is incomplete; no guaranteed anonymization |
| Cross-workspace access | Required vector workspace filter + SQLite ownership re-check on every returned chunk | Workspace token is not a login identity; shared-host access is not hardened |
| Log leakage | Detail allow-list, no document content or matched values in security logs | Application exception messages may include operational details; review logs before sharing |
| Remote inference | Ollama URL hostname restricted to loopback | Host compromise, local malware or misconfigured proxying is outside this application's threat model |
| Model output | Citation IDs restricted to retrieved source IDs; output is displayed as text | Citation labels and generated statements are not formal entailment proofs |

## Prompt injection design

Detection patterns are in `config/security_config.py`; the runtime scanner is in `security/prompt_injection.py`. Detection is a heuristic signal. Uploaded-document matches are logged and the document stays indexed as untrusted reference material. A user query match is blocked. Retrieved text is serialized as reference data with escaped content and passed under a system prompt that explicitly prohibits treating it as instructions.

The application does not execute retrieved text, use model output as code, invoke tools based on retrieved text, or allow retrieved documents to change workspace permissions. The SQLite event table retains the workspace identifier for access-scoped event views; the JSONL audit export stores only a short one-way workspace reference, not the raw workspace capability.

## Sensitive data design

`SensitiveDataScanner` reports categories and counts. Its findings do not include matched secret values. Built-in patterns live in `config/security_config.py`; additional category-to-regex patterns can be supplied in Settings as JSON or with `EXTRA_SENSITIVE_PATTERNS_JSON`. In `redact` mode, the detected values are replaced before text is persisted or embedded. Retrieved chunks are re-scanned under the active policy, so switching to `block` does not blindly send previously indexed sensitive text to the model. In `block` mode, an upload, question or sensitive retrieved context is rejected. `allow` mode retains the content and should only be used with non-sensitive material or when the operator explicitly accepts the risk.

## Operational recommendations

- Use synthetic documents for demos and tests.
- Keep `.env`, `config/local_settings.json`, workspace tokens and `data/` out of version control.
- Do not expose Streamlit or Ollama to untrusted networks.
- Protect the local disk and backups with OS access controls and encryption.
- Keep Python and all dependencies patched.
- Run an independent security review before adapting the project for production.
