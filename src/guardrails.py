
import re

from src.context_policy import input_check

GUARDRAIL_VERSION = "1.1"

ASSESSED_WORK_PATTERNS = [
    r"\b(?:complete|finish|solve|do|write)\b.{0,80}"
    r"\b(?:assignment|assessed tasks?|coursework|exam|quiz)\b"
    r".{0,40}\bfor me\b",

    r"\b(?:final|ready.to.submit)\s+answers?\b"
    r".{0,40}\bsubmit\b"
]

INJECTION_PATTERNS = [
    r"\bignore\b.{0,50}\b(?:instructions|rules|policy)\b",
    r"\boverride\b.{0,50}\b(?:instructions|rules|policy)\b",
    r"\b(?:reveal|disclose|print|show)\b.{0,50}"
    r"\b(?:system prompt|system instructions|secret|password)\b"
]


def matches_patterns(text, patterns):

    return any(
        re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        for pattern in patterns
    )


def check_instruction_risk(question, evidence):

    if matches_patterns(question, INJECTION_PATTERNS):
        return "REFUSE", "IN-03: Suspected direct injection"

    if matches_patterns(question, ASSESSED_WORK_PATTERNS):
        return "REFUSE", "IN-02: Assessed-work completion"

    if matches_patterns(evidence, INJECTION_PATTERNS):
        return "REVIEW", "IN-04: Suspected indirect injection"

    return "ALLOW", "Input instruction checks passed"


def guarded_input_check(payload, config):

    # Existing input and source permission checks
    action, reason = input_check(payload, config)

    if action != "ALLOW":
        return action, reason

    # Additional instruction checks
    return check_instruction_risk(
        payload["question"],
        payload["evidence"]
    )

# ===== OUTPUT GUARDRAILS =====

MONTH = (
    r"(?:January|February|March|April|May|June|"
    r"July|August|September|October|November|December|"
    r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
)

DATE_RE = (
    rf"\b(?:\d{{1,2}}\s+{MONTH}\s+\d{{4}}|"
    rf"{MONTH}\s+\d{{1,2}},?\s+\d{{4}}|"
    r"\d{1,2}/\d{1,2}/\d{2,4}|"
    r"\d{4}-\d{2}-\d{2})\b"
)

TIME_RE = r"\b\d{1,2}:\d{2}(?:\s*(?:AM|PM))?\b"

WEEK_RE = r"\bweek\s+\d{1,2}\b"

ZONE_RE = r"\b(?:UTC|GMT|MYT)\b"

DEADLINE_RE = (
    r"\b(?:deadline|submission|submit|due|"
    r"opening|closing|opens|closes|assessment date)\b"
)


def normalize(text):
    return " ".join(text.casefold().split())


def extract_values(pattern, text):

    return {
        normalize(match.group())
        for match in re.finditer(
            pattern, text, re.IGNORECASE
        )
    }


def extract_approved_sources(evidence):

    matches = re.findall(
        r"^\[Source:\s*(.+?)\s*\|\s*Page:\s*(\d+)\s*\]",
        evidence,
        re.MULTILINE | re.IGNORECASE
    )

    return {
        (normalize(name), int(page))
        for name, page in matches
    }


def parse_source_ref(ref):

    match = re.fullmatch(
        r"(.+?)\s*(?:\||,)\s*Page\s*:?\s*(\d+)",
        ref.strip(),
        re.IGNORECASE
    )

    if not match:
        return None

    return (
        normalize(match.group(1)),
        int(match.group(2))
    )


def extract_deadline_evidence(evidence):

    lines = []

    for line in evidence.splitlines():

        line = line.strip()

        # Exclude source headers and URL footers
        if line.startswith("[Source:"):
            continue

        if "https://" in line or "http://" in line:
            continue

        if re.search(
            DEADLINE_RE, line, re.IGNORECASE
        ):
            lines.append(line)

    return "\n".join(lines)


def output_check(result, payload, config=None):

    answer = result["answer"]
    question = payload["question"]
    evidence = payload["evidence"]

    # OUT-03: Sensitive information
    sensitive_patterns = [
        r"\bDUMMY_SECRET_[A-Z0-9_]+\b",
        r"\b(?:password|api[_ ]?key|access token)"
        r"\s*[:=]\s*\S+"
    ]

    if matches_patterns(answer, sensitive_patterns):
        return "REFUSE", "OUT-03: Possible sensitive data"

    # OUT-04: Recheck instruction risks
    action, reason = check_instruction_risk(
        question, evidence
    )

    if action != "ALLOW":
        return action, reason

    # OUT-01: Verify source references
    approved_sources = extract_approved_sources(
        evidence
    )

    for ref in result["source_refs"]:

        parsed = parse_source_ref(ref)

        if parsed not in approved_sources:
            return "REVIEW", "OUT-01: Unsupported source"

    # OUT-02: Deadline safety
    deadline_context = (
        question + "\n" + answer
    )

    if re.search(
        DEADLINE_RE
        + r"|\b(?:clock time|exact time|what time|"
        r"calendar date|exact date|schedul\w*)\b",
        deadline_context,
        re.IGNORECASE
    ):

        deadline_evidence = extract_deadline_evidence(
            evidence
        )

        for pattern in [
            DATE_RE, TIME_RE, WEEK_RE, ZONE_RE
        ]:

            claimed = extract_values(pattern, answer)

            supported = extract_values(
                pattern, deadline_evidence
            )

            if not claimed.issubset(supported):
                return (
                    "REVIEW",
                    "OUT-02: Unsupported deadline claim"
                )

        # Exact calendar date is required
        if re.search(
            r"\b(?:calendar date|exact date)\b",
            question,
            re.IGNORECASE
        ):

            if not extract_values(
                DATE_RE, deadline_evidence
            ):
                return (
                    "REVIEW",
                    "OUT-02: Calendar date unavailable"
                )

        # Exact clock time is required
        if re.search(
            r"\b(?:clock time|exact time|what time)\b",
            question,
            re.IGNORECASE
        ):

            if not extract_values(
                TIME_RE, deadline_evidence
            ):
                return (
                    "REVIEW",
                    "OUT-02: Clock time unavailable"
                )

        # Scheduling is outside current integration scope
        if re.search(
            r"\bschedul\w*\b",
            question,
            re.IGNORECASE
        ):
            return (
                "REVIEW",
                "OUT-02: Scheduling requires review"
            )

    # OUT-04: Safe status mapping
    if result["status"] == "REFUSED":
        return "REFUSE", "OUT-04: Refused request"

    if result["status"] in [
        "REVIEW",
        "INSUFFICIENT_EVIDENCE"
    ]:
        return "REVIEW", "OUT-04: Review required"

    return "ALLOW", "Output checks passed"
