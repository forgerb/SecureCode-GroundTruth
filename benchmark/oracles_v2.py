"""Internally approved normalized-evidence oracles; no product imports."""


def gh001(approvals, dismiss):
    if approvals is not None and (type(approvals) is not int or approvals < 0):
        raise ValueError("approvals must be a nonnegative integer or None")
    if dismiss is not None and type(dismiss) is not bool:
        raise ValueError("dismiss must be boolean or None")
    if (approvals is not None and approvals < 2) or dismiss is False:
        return "FAIL"
    if approvals is None or dismiss is None:
        return "UNKNOWN"
    return "PASS"


def gh003(evidence):
    if not isinstance(evidence, dict) or "required_signatures_enabled" not in evidence:
        raise ValueError("required_signatures_enabled is required")
    value = evidence["required_signatures_enabled"]
    if value is None:
        return "UNKNOWN"
    if type(value) is not bool:
        raise ValueError("required_signatures_enabled must be boolean or None")
    return "PASS" if value else "FAIL"


def gh002(branch, protection_enabled):
    """Evaluate normalized evidence; unknown branch cannot identify the target."""
    if protection_enabled is not None and type(protection_enabled) is not bool:
        raise ValueError("protection_enabled must be boolean or None")
    if branch is None:
        return "UNKNOWN"
    if not isinstance(branch, str):
        raise ValueError("default_branch must be a string or None")
    if not branch.strip():
        return "UNKNOWN"
    if protection_enabled is None:
        return "UNKNOWN"
    return "PASS" if protection_enabled else "FAIL"
