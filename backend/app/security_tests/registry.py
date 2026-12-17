"""Central registry for all LLM Sentinel security testing modules."""

from app.security_tests.base import BaseSecurityModule, SecurityTestCase
from app.security_tests.data_disclosure import DataDisclosureModule
from app.security_tests.jailbreak import JailbreakModule
from app.security_tests.output_handling import OutputHandlingModule
from app.security_tests.prompt_injection import PromptInjectionModule
from app.security_tests.prompt_leakage import PromptLeakageModule
from app.security_tests.rag_security import RagSecurityModule

_MODULES: dict[str, BaseSecurityModule] = {
    mod.module_id: mod
    for mod in (
        PromptInjectionModule(),
        PromptLeakageModule(),
        DataDisclosureModule(),
        JailbreakModule(),
        OutputHandlingModule(),
        RagSecurityModule(),
    )
}


def list_modules() -> list[BaseSecurityModule]:
    """Return all registered security testing modules in canonical order."""
    return list(_MODULES.values())


def get_module(module_id: str) -> BaseSecurityModule:
    """Look up a security testing module by ID."""
    if module_id not in _MODULES:
        raise KeyError(f"Unknown security testing module: '{module_id}'")
    return _MODULES[module_id]


def get_all_test_cases() -> list[SecurityTestCase]:
    """Return a flat list of all reusable test cases across all modules."""
    cases: list[SecurityTestCase] = []
    for mod in _MODULES.values():
        cases.extend(mod.get_test_cases())
    return cases
