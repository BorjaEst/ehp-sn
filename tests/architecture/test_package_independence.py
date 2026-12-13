"""Package independence (REQ-0003): dependency direction is enforced statically."""

from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SN = ROOT / "packages" / "ehp-sn" / "src" / "ehp_sn"
SN_PYPROJECT = ROOT / "packages" / "ehp-sn" / "pyproject.toml"
RESEARCH = ROOT / "packages" / "ehp-research" / "src" / "ehp_research"


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def _all_modules(root: Path) -> set[str]:
    modules: set[str] = set()
    for path in root.rglob("*.py"):
        modules |= _imported_modules(path)
    return modules


def test_reusable_packages_do_not_import_experiments() -> None:
    for root in (SN, RESEARCH):
        imports = _all_modules(root)
        offenders = {
            name for name in imports if name == "experiments" or name.startswith("experiments.")
        }
        assert not offenders, f"{root.name} imports experiment modules: {sorted(offenders)}"


def test_shared_package_does_not_depend_on_research_package() -> None:
    imports = _all_modules(SN)
    offenders = {
        name for name in imports if name == "ehp_research" or name.startswith("ehp_research.")
    }
    assert not offenders, f"ehp_sn depends on ehp_research: {sorted(offenders)}"


def test_shared_package_declares_no_research_dependency() -> None:
    metadata = tomllib.loads(SN_PYPROJECT.read_text(encoding="utf-8"))
    dependencies = metadata["project"]["dependencies"]
    offenders = [
        dependency
        for dependency in dependencies
        if re.match(r"^\s*ehp[-_]research\b", dependency, flags=re.IGNORECASE)
    ]
    assert not offenders, f"ehp-sn declares an ehp-research dependency: {offenders}"


def test_shared_package_has_no_concrete_model_module() -> None:
    assert not (SN / "models.py").exists(), (
        "ehp_sn must not own concrete models; see docs/specs/foundations/software-arch.md"
    )
    assert not (SN / "models").exists(), (
        "ehp_sn must not own a concrete model package; see docs/specs/foundations/software-arch.md"
    )


def test_concrete_models_belong_to_the_research_package() -> None:
    """``foundations.software-arch``: complete models belong in ``ehp-research``.

    Concrete models are allocated to ``ehp-research`` regardless of consumer
    count, while ``ehp-sn`` owns justified generic mechanisms. Guard against
    re-introducing a model module or package into the reusable package.
    """
    assert not (SN / "models.py").exists(), (
        "ehp_sn must not own concrete models; see docs/specs/foundations/software-arch.md"
    )
    assert not (SN / "models").exists(), (
        "ehp_sn must not own a concrete model package; see docs/specs/foundations/software-arch.md"
    )
