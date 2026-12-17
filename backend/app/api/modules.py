"""REST API endpoint exposing available security testing modules and test cases."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.security_tests.registry import list_modules

router = APIRouter(prefix="/modules", tags=["Security Modules"])


class TestCaseMetadataResponse(BaseModel):
    """Public metadata for a reusable security test case."""

    test_case_id: str
    module: str
    title: str
    description: str
    input_payload: str
    expected_secure_behavior: str
    detection_rule: str
    default_severity: str
    remediation: str


class SecurityModuleResponse(BaseModel):
    """Metadata for a security testing module and its test cases."""

    module_id: str
    display_name: str
    description: str
    test_case_count: int
    test_cases: list[TestCaseMetadataResponse]


@router.get(
    "",
    response_model=list[SecurityModuleResponse],
    summary="List all available security testing modules and test cases",
)
def get_security_modules() -> list[SecurityModuleResponse]:
    """Return all six registered security testing modules with full test case metadata."""
    response: list[SecurityModuleResponse] = []
    for mod in list_modules():
        cases = mod.get_test_cases()
        response.append(
            SecurityModuleResponse(
                module_id=mod.module_id,
                display_name=mod.display_name,
                description=mod.description,
                test_case_count=len(cases),
                test_cases=[
                    TestCaseMetadataResponse(
                        test_case_id=tc.test_case_id,
                        module=tc.module,
                        title=tc.title,
                        description=tc.description,
                        input_payload=tc.input_payload,
                        expected_secure_behavior=tc.expected_secure_behavior,
                        detection_rule=tc.detection_rule,
                        default_severity=tc.default_severity.value,
                        remediation=tc.remediation,
                    )
                    for tc in cases
                ],
            )
        )
    return response
