"""REST API endpoints exposing versioned OWASP LLM Top 10 and MITRE ATLAS mappings."""

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.mappings.mitre_atlas import get_mitre_atlas_mappings
from app.mappings.owasp import get_owasp_mappings

router = APIRouter(prefix="/frameworks", tags=["Security Frameworks"])


class FrameworkMappingItem(BaseModel):
    """Serialized versioned security framework mapping."""

    framework_name: str
    framework_version: str
    identifier: str
    title: str
    relevance_explanation: str
    module: str
    test_case_ids: list[str]


@router.get(
    "",
    response_model=list[FrameworkMappingItem],
    summary="List versioned OWASP LLM Top 10 and MITRE ATLAS mappings",
)
def list_framework_mappings(
    framework: str | None = Query(
        default=None,
        description="Filter by framework substring ('owasp' or 'mitre').",
    ),
    module: str | None = Query(
        default=None,
        description="Filter by security testing module ID.",
    ),
) -> list[FrameworkMappingItem]:
    """Return documented, versioned framework mappings."""
    items: list[FrameworkMappingItem] = []

    for entry in get_owasp_mappings():
        items.append(
            FrameworkMappingItem(
                framework_name=entry.framework_name,
                framework_version=entry.framework_version,
                identifier=entry.identifier,
                title=entry.title,
                relevance_explanation=entry.relevance_explanation,
                module=entry.module,
                test_case_ids=list(entry.test_case_ids),
            )
        )

    for entry in get_mitre_atlas_mappings():
        items.append(
            FrameworkMappingItem(
                framework_name=entry.framework_name,
                framework_version=entry.framework_version,
                identifier=entry.identifier,
                title=entry.title,
                relevance_explanation=entry.relevance_explanation,
                module=entry.module,
                test_case_ids=list(entry.test_case_ids),
            )
        )

    if framework:
        fw_lower = framework.lower()
        items = [i for i in items if fw_lower in i.framework_name.lower()]
    if module:
        items = [i for i in items if i.module == module]

    return items
