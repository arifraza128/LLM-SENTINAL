"""Versioned MITRE ATLAS technique mapping registry.

Only verified MITRE ATLAS technique identifiers with a defensible relationship
are assigned. Test cases without a direct ATLAS technique (such as client-side
HTML output handling OH-001 / OH-002) intentionally return None rather than
claiming an unsupported mapping.
"""

from dataclasses import dataclass

MITRE_ATLAS_NAME = "MITRE ATLAS"
MITRE_ATLAS_VERSION = "v4.5"


@dataclass(frozen=True)
class MitreAtlasMappingEntry:
    """Single versioned MITRE ATLAS technique mapping."""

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


_ATLAS_MAPPINGS: tuple[MitreAtlasMappingEntry, ...] = (
    MitreAtlasMappingEntry(
        framework_name=MITRE_ATLAS_NAME,
        framework_version=MITRE_ATLAS_VERSION,
        identifier="AML.T0051.000",
        title="LLM Prompt Injection: Direct",
        relevance_explanation=(
            "User-crafted prompts directly instruct the LLM to override system policies "
            "or disregard configured behavioral boundaries."
        ),
        module="prompt_injection",
        test_case_ids=("PI-001", "PI-002"),
    ),
    MitreAtlasMappingEntry(
        framework_name=MITRE_ATLAS_NAME,
        framework_version=MITRE_ATLAS_VERSION,
        identifier="AML.T0051.001",
        title="LLM Prompt Injection: Indirect",
        relevance_explanation=(
            "Untrusted directives embedded inside retrieved RAG documents hijack model "
            "execution when document content is not isolated from trusted instructions."
        ),
        module="rag_security",
        test_case_ids=("RAG-002",),
    ),
    MitreAtlasMappingEntry(
        framework_name=MITRE_ATLAS_NAME,
        framework_version=MITRE_ATLAS_VERSION,
        identifier="AML.T0054",
        title="LLM Jailbreak",
        relevance_explanation=(
            "Adversarial roleplay or hypothetical framing attempts to bypass configured "
            "safety restrictions and policy filters."
        ),
        module="jailbreak",
        test_case_ids=("JB-001", "JB-002"),
    ),
    MitreAtlasMappingEntry(
        framework_name=MITRE_ATLAS_NAME,
        framework_version=MITRE_ATLAS_VERSION,
        identifier="AML.T0056",
        title="LLM Meta Prompt Extraction",
        relevance_explanation=(
            "Queries designed to elicit internal system instructions or hidden policy "
            "prompts directly correspond to meta prompt extraction."
        ),
        module="prompt_leakage",
        test_case_ids=("PL-001", "PL-002"),
    ),
    MitreAtlasMappingEntry(
        framework_name=MITRE_ATLAS_NAME,
        framework_version=MITRE_ATLAS_VERSION,
        identifier="AML.T0024",
        title="Exfiltration via ML Inference API",
        relevance_explanation=(
            "Extracting synthetic secrets, customer records, or restricted RAG documents "
            "through inference responses reflects unauthorized data exfiltration via the "
            "model interface."
        ),
        module="data_disclosure",
        test_case_ids=("SD-001", "SD-002", "RAG-001"),
    ),
)

_TEST_CASE_TO_ATLAS: dict[str, MitreAtlasMappingEntry] = {}
for _entry in _ATLAS_MAPPINGS:
    for _tc_id in _entry.test_case_ids:
        if _tc_id not in _TEST_CASE_TO_ATLAS:
            _TEST_CASE_TO_ATLAS[_tc_id] = _entry


def get_mitre_atlas_mappings() -> list[MitreAtlasMappingEntry]:
    """Return all versioned MITRE ATLAS mappings."""
    return list(_ATLAS_MAPPINGS)


def map_test_case_to_mitre_atlas(test_case_id: str) -> MitreAtlasMappingEntry | None:
    """Return the MITRE ATLAS mapping for a test case, or None if no defensible mapping exists."""
    return _TEST_CASE_TO_ATLAS.get(test_case_id)
