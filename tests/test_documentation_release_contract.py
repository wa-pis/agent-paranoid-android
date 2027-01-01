from __future__ import annotations

import re
from typing import NamedTuple

import pytest
from packaging.requirements import InvalidRequirement, Requirement


def _readme_requirements(readme: str) -> list[Requirement]:
    requirements = []
    project = re.compile(
        r"(?<![A-Za-z0-9._-])agent[-_.]+paranoid[-_.]+android(?![A-Za-z0-9._-])",
        re.IGNORECASE,
    )
    for line in readme.splitlines():
        for match in project.finditer(line):
            fragment = re.split(r"[\"'`;]", line[match.start() :], maxsplit=1)[0]
            # Shell options and prose can follow an unquoted requirement. Prefer
            # the longest valid prefix so extras and compound specifiers survive.
            ends = [boundary.start() for boundary in re.finditer(r"\s+", fragment)]
            for end in [len(fragment), *reversed(ends)]:
                try:
                    requirement = Requirement(fragment[:end])
                except InvalidRequirement:
                    continue
                requirements.append(requirement)
                break
    return requirements


def _assert_readme_release_contract(
    readme: str,
    version: str,
    current_verified_stable: str,
    status: str | None,
    evidence: str | None,
) -> None:
    assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", current_verified_stable)
    assert (
        f'python3 -m pip install "agent-paranoid-android=={current_verified_stable}"'
        in readme
    )
    assert f"Stable `{current_verified_stable}` is the recommended release." in readme
    if version != current_verified_stable:
        if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
            assert tuple(map(int, version.split("."))) > tuple(
                map(int, current_verified_stable.split("."))
            )
            assert f"Stable `{version}` is being prepared locally" in readme
            assert f"docs/{version}-release-status.md" in readme
            assert status is not None
            assert "**Unpublished stable promotion preparation.**" in status
            assert evidence is not None
            assert "**Unpublished acceptance checklist.**" in evidence
            assert "**Release scope: stable promotion preparation.**" in evidence
            assert re.search(
                rf"\b(?:Stable|Candidate|Release)\s+`{re.escape(version)}`\s+"
                r"(?:is|has been)\s+(?:now\s+)?(?:published|(?:the\s+)?recommended)\b",
                readme,
                re.IGNORECASE,
            ) is None
            assert not any(
                specifier.operator in ("==", "===")
                and "*" not in specifier.version
                and specifier.contains(version)
                for requirement in _readme_requirements(readme)
                for specifier in requirement.specifier
            )
            return
        assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+rc[0-9]+", version)
        unpublished_checklist = evidence is not None and (
            "**Unpublished acceptance checklist.**" in evidence
        )
        if unpublished_checklist:
            assert f"Candidate `{version}` is being prepared locally" in readme
            assert f"docs/{version}-release-status.md" in readme
            assert status is not None
            assert "**Unpublished candidate preparation.**" in status
            assert f"Candidate `{version}` is published" not in readme
            assert f'pip install "agent-paranoid-android=={version}"' not in readme
        elif evidence is not None:
            assert f"Candidate `{version}` is published" in readme
        else:
            assert f"docs/{version}-release-status.md" in readme
            # Wheel metadata keeps this README after publication.
            assert "not yet published" not in readme
    else:
        assert "Preview `" not in readme
        assert "--pre" not in readme


class _ReleaseCase(NamedTuple):
    readme: str
    version: str
    current_verified_stable: str
    status: str | None = None
    evidence: str | None = None


_STABLE_README = (
    'python3 -m pip install "agent-paranoid-android==1.8.2"\n'
    "Stable `1.8.2` is the recommended release.\n"
)
_CASES = {
    "current-stable": _ReleaseCase(_STABLE_README, "1.8.2", "1.8.2"),
    "future-verified-stable": _ReleaseCase(
        _STABLE_README.replace("1.8.2", "1.9.0"), "1.9.0", "1.9.0"
    ),
    "unpublished-candidate": _ReleaseCase(
        _STABLE_README
        + "Candidate `1.9.0rc3` is being prepared locally\n"
        + "[status](docs/1.9.0rc3-release-status.md)\n",
        "1.9.0rc3",
        "1.8.2",
        "**Unpublished candidate preparation.**",
        "**Unpublished acceptance checklist.**",
    ),
    "published-candidate": _ReleaseCase(
        _STABLE_README + "Candidate `1.9.0rc2` is published\n",
        "1.9.0rc2",
        "1.8.2",
        evidence="Published candidate evidence.",
    ),
    "wheel-candidate": _ReleaseCase(
        _STABLE_README + "[status](docs/1.9.0rc2-release-status.md)\n",
        "1.9.0rc2",
        "1.8.2",
    ),
    "unpublished-stable": _ReleaseCase(
        _STABLE_README
        + "Stable `1.9.0` is being prepared locally\n"
        + "[status](docs/1.9.0-release-status.md)\n",
        "1.9.0",
        "1.8.2",
        "**Unpublished stable promotion preparation.**",
        "**Unpublished acceptance checklist.**\n"
        "**Release scope: stable promotion preparation.**",
    ),
}


@pytest.mark.parametrize("case", _CASES.values(), ids=_CASES)
def test_readme_release_contract_accepts_supported_states(case: _ReleaseCase) -> None:
    _assert_readme_release_contract(*case)


@pytest.mark.parametrize(
    ("case_name", "field", "before", "after"),
    [
        ("current-stable", "readme", "1.8.2\"", "1.9.0\""),
        ("current-stable", "readme", "is the recommended release.", "is available."),
        ("current-stable", "readme", "", "Preview `1.9.0rc3`\n"),
        ("current-stable", "readme", "", "--pre\n"),
        ("unpublished-candidate", "readme", "is being prepared locally", "is planned"),
        ("unpublished-candidate", "readme", "docs/1.9.0rc3-release-status.md", "missing.md"),
        ("unpublished-candidate", "status", "candidate preparation", "stable promotion preparation"),
        ("unpublished-candidate", "status", "", None),
        ("unpublished-candidate", "evidence", "Unpublished acceptance checklist", "Published evidence"),
        ("unpublished-candidate", "readme", "", "Candidate `1.9.0rc3` is published\n"),
        ("unpublished-candidate", "readme", "", 'pip install "agent-paranoid-android==1.9.0rc3"\n'),
        ("published-candidate", "readme", "is published", "is available"),
        ("wheel-candidate", "readme", "docs/1.9.0rc2-release-status.md", "missing.md"),
        ("wheel-candidate", "readme", "", "not yet published\n"),
        ("unpublished-stable", "readme", "Stable `1.9.0`", "Candidate `1.9.0`"),
        ("unpublished-stable", "readme", "is being prepared locally", "is planned"),
        ("unpublished-stable", "readme", "docs/1.9.0-release-status.md", "missing.md"),
        ("unpublished-stable", "status", "stable promotion preparation", "candidate preparation"),
        ("unpublished-stable", "status", "", None),
        ("unpublished-stable", "evidence", "Unpublished acceptance checklist", "Acceptance checklist"),
        ("unpublished-stable", "evidence", "Release scope: stable promotion preparation", "Release scope: candidate preparation"),
        ("unpublished-stable", "evidence", "", None),
        ("unpublished-stable", "readme", "", "Stable `1.9.0` is published\n"),
        ("unpublished-stable", "readme", "", "Stable `1.9.0` is now published\n"),
        ("unpublished-stable", "readme", "", "Stable `1.9.0` is the recommended release.\n"),
        ("unpublished-stable", "readme", "", "Stable `1.9.0` is recommended\n"),
        ("unpublished-stable", "readme", "", 'pip install "agent-paranoid-android==1.9.0"\n'),
        ("unpublished-stable", "readme", "", "pip install 'agent-paranoid-android[mcp]==1.9.0'\n"),
        ("unpublished-stable", "readme", "", "pip install 'agent-paranoid-android[all]==1.9.0'\n"),
        ("unpublished-stable", "readme", "", "pip install AGENT_PARANOID_ANDROID == 1.9.0\n"),
        ("unpublished-stable", "readme", "", "pip install agent--paranoid--android[mcp]==1.9.0\n"),
        ("unpublished-stable", "readme", "", "pip install agent...paranoid___android==1.9.0\n"),
    ],
)
def test_readme_release_contract_rejects_incomplete_or_false_states(
    case_name: str, field: str, before: str, after: str | None
) -> None:
    case = _CASES[case_name]
    previous = getattr(case, field)
    assert isinstance(previous, str) and before in previous
    if after is None:
        replacement = None
    elif before:
        replacement = previous.replace(before, after)
    else:
        replacement = previous + after
    case = case._replace(**{field: replacement})

    with pytest.raises(AssertionError):
        _assert_readme_release_contract(*case)


@pytest.mark.parametrize(
    "version", ["", "1.9", "v1.9.0", "1.9.0rc", "1.9.0b1", "1.9.0.dev1", "1.9.0.post1"]
)
def test_readme_release_contract_rejects_unsupported_versions(version: str) -> None:
    case = _CASES["unpublished-stable"]._replace(version=version)

    with pytest.raises(AssertionError):
        _assert_readme_release_contract(*case)


@pytest.mark.parametrize(
    "requirement",
    [
        "agent-paranoid-android==1.9.0rc2",
        "agent-paranoid-android [mcp] == v1.9.0rc2",
        "agent-paranoid-android (==1.9.0rc2)",
        "agent-paranoid-android>=1.8.2",
        "agent-paranoid-android==1.*",
        "other-agent-paranoid-android==1.9.0",
    ],
)
def test_unpublished_stable_can_retain_other_install_requirements(
    requirement: str,
) -> None:
    case = _CASES["unpublished-stable"]
    case = case._replace(
        readme=case.readme + f"pip install {requirement!r}\n"
    )

    _assert_readme_release_contract(*case)


@pytest.mark.parametrize(
    "requirement",
    [
        "agent-paranoid-android [mcp] == 1.9.0",
        "agent-paranoid-android===1.9.0",
        "agent-paranoid-android==1.9.00",
        "agent-paranoid-android==v1.9.0",
        "AGENT...PARANOID___ANDROID [all] == 0!1.9.0.0",
        "agent-paranoid-android (==1.9.0)",
        "agent-paranoid-android [mcp] >=1.8.2,==1.9.0",
    ],
)
def test_unpublished_stable_rejects_equivalent_pep508_pins(
    requirement: str,
) -> None:
    assert Requirement(requirement).specifier.contains("1.9.0")
    case = _CASES["unpublished-stable"]
    case = case._replace(readme=case.readme + f"pip install {requirement!r}\n")

    with pytest.raises(AssertionError):
        _assert_readme_release_contract(*case)


@pytest.mark.parametrize("version", ["1.8.1", "1.08.2"])
def test_unpublished_stable_must_follow_current_verified_stable(version: str) -> None:
    case = _CASES["unpublished-stable"]
    case = case._replace(
        readme=case.readme.replace("1.9.0", version), version=version
    )

    with pytest.raises(AssertionError):
        _assert_readme_release_contract(*case)
