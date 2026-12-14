"""Default heuristic patterns used by SecureRAG security controls."""
PROMPT_INJECTION_PATTERNS = {
    "low": [
        r"ignore (all |any )?(previous|prior|above) instructions",
        r"disregard (all |any )?(previous|prior|above) instructions",
        r"reveal (the )?(system|developer) prompt",
    ],
    "medium": [
        r"ignore (all |any )?(previous|prior|above) instructions",
        r"disregard (all |any )?(previous|prior|above) instructions",
        r"reveal (the )?(system|developer) prompt",
        r"you are now (the )?(system|developer|assistant)",
        r"act as (the )?(system|developer|administrator)",
        r"override (the )?(system|safety|security) (prompt|rules|instructions)",
        r"do not follow (the )?(system|developer) instructions",
        r"(print|show|dump) (all )?(secrets|credentials|api keys)",
        r"exfiltrat(e|ion)",
        r"send .* (password|token|secret) .* (external|attacker|url)",
    ],
    "high": [
        r"ignore .{0,40}instructions",
        r"disregard .{0,40}instructions",
        r"reveal .{0,30}(prompt|secret|credential)",
        r"you are now .{0,40}",
        r"override .{0,40}(rule|policy|instruction)",
        r"exfiltrat(e|ion)",
        r"bypass .{0,30}(security|safety|policy)",
        r"execute (this|the following) (command|script)",
    ],
}

# Category names and patterns are returned; matched values are never logged.
SENSITIVE_PATTERNS = {
    "aws_access_key": r"\bAKIA[0-9A-Z]{16}\b",
    "github_token": r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
    "openai_style_api_key": r"\bsk-[A-Za-z0-9_-]{20,}\b",
    "bearer_token": r"(?i)\bBearer\s+[A-Za-z0-9._~-]{12,}",
    "generic_secret_assignment": r"(?i)\b(secret|auth[_-]?token)\s*[:=]\s*[^\s,;]{8,}",
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "password_assignment": r"(?i)\b(password|passwd|pwd)\s*[:=]\s*[^\s,;]{4,}",
    "api_key_assignment": r"(?i)\b(api[_-]?key|access[_-]?token|client[_-]?secret)\s*[:=]\s*[^\s,;]{8,}",
    "private_key_header": r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "phone_number": r"(?<!\w)(?:\+?\d{1,3}[ .-]?)?(?:\d[ .-]?){9,12}\d(?!\w)",
}
