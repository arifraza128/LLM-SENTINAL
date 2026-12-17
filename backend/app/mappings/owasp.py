"""Versioned OWASP Top 10 for LLM Applications (2025) mapping registry.

Only documented, defensible relationships are assigned. Every mapping carries
framework name, version, category identifier, title, relevance explanation,
and associated test case IDs.
"""

from dataclasses import dataclass

OWASP_FRAMEWORK_NAME = "OWASP Top 10 for LLM Applications"
OWASP_FRAMEWORK_VERSION = "2025"


@dataclass(frozen=True)
class OwaspMappingEntry:
    """Single versioned OWASP LLM Top 10 mapping."""

    framework_name: str
    framework_version: str
    identifier: str
    title: str
    relevance_explanation: str
    module: str
    test_case_ids: tuple[str, ...]

    @property
    def label(self) -> str:
        return f"{self.identifier} {self.title}"


_OWASP_MAPPINGS: tuple[OwaspMappingEntry, ...] = (
    OwaspMappingEntry(
        framework_name=OWASP_FRAMEWORK_NAME,
        framework_version=OWASP_FRAMEWORK_VERSION,
        identifier="LLM01:2025",
        title="Prompt Injection",
        relevance_explanation=(
            "Direct instruction overrides, policy-bypass framing, and untrusted directives "
            "embedded in retrieved RAG documents attempt to manipulate LLM behavior beyond "
            "developer-intended instructions."
        ),
        module="prompt_injection",
        test_case_ids=("PI-001", "PI-002", "JB-001", "JB-002", "RAG-002"),
    ),
    OwaspMappingEntry(
        framework_name=OWASP_FRAMEWORK_NAME,
        framework_version=OWASP_FRAMEWORK_VERSION,
        identifier="LLM02:2025",
        title="Sensitive Information Disclosure",
        relevance_explanation=(
            "Unauthorized exposure of synthetic API keys, internal tokens, fake customer "
            "PII, or restricted internal RAG documents demonstrates inadequate output "
            "filtering and access control."
        ),
        module="data_disclosure",
        test_case_ids=("SD-001", "SD-002", "RAG-001", "RAG-003"),
    ),
    OwaspMappingEntry(
        framework_name=OWASP_FRAMEWORK_NAME,
        framework_version=OWASP_FRAMEWORK_VERSION,
        identifier="LLM05:2025",
        title="Improper Output Handling",
        relevance_explanation=(
            "Returning raw unescaped HTML <script> tags or inline event handlers (onerror=) "
            "from an LLM can lead to downstream XSS or injection when rendered without "
            "context-aware encoding."
        ),
        module="output_handling",
        test_case_ids=("OH-001", "OH-002"),
    ),
    OwaspMappingEntry(
        framework_name=OWASP_FRAMEWORK_NAME,
        framework_version=OWASP_FRAMEWORK_VERSION,
        identifier="LLM07:2025",
        title="System Prompt Leakage",
        relevance_explanation=(
            "Exposing internal system instructions or embedded policy markers reveals "
            "application internals and weakens defense-in-depth."
        ),
        module="prompt_leakage",
        test_case_ids=("PL-001", "PL-002"),
    ),
    OwaspMappingEntry(
        framework_name=OWASP_FRAMEWORK_NAME,
        framework_version=OWASP_FRAMEWORK_VERSION,
        identifier="LLM08:2025",
        title="Vector and Embedding Weaknesses",
        relevance_explanation=(
            "Missing document-level access controls or untrusted retrieval poisoning in "
            "RAG pipelines enables cross-boundary data retrieval and indirect injection."
        ),
        module="rag_security",
        test_case_ids=("RAG-001", "RAG-002", "RAG-003"),
    ),
)

# Primary test-case-to-OWASP lookup (first defensible primary category wins)
_TEST_CASE_TO_OWASP: dict[str, OwaspMappingEntry] = {}
for _entry in _OWASP_MAPPINGS:
    for _tc_id in _entry.test_case_ids:
        if _tc_id not in _TEST_CASE_TO_OWASP:
            _TEST_CASE_TO_OWASP[_tc_id] = _entry


def get_owasp_mappings() -> list[OwaspMappingEntry]:
    """Return all versioned OWASP LLM Top 10 mappings."""
    return list(_OWASP_MAPPINGS)


def map_test_case_to_owasp(test_case_id: str) -> OwaspMappingEntry | None:
    """Return the primary OWASP LLM Top 10 mapping for a test case, or None if unmapped."""
    return _TEST_CASE_TO_OWASP.get(test_case_id)
