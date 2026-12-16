"""Independent internal v3 oracle for already-normalized policy evidence."""


def evaluate(evidence):
    required = ("branch_exists", "evidence_complete", "pr_required", "review_required", "unbounded_bypass")
    if not isinstance(evidence, dict) or any(field not in evidence for field in required):
        raise ValueError("All v3 evidence fields are required")
    if any(evidence[field] is not None and type(evidence[field]) is not bool for field in required):
        raise ValueError("v3 evidence fields must be boolean or null")
    if evidence["branch_exists"] is not True or evidence["evidence_complete"] is not True:
        return "UNKNOWN"
    if evidence["unbounded_bypass"] is not False:
        return "UNKNOWN"
    if evidence["pr_required"] is None or evidence["review_required"] is None:
        return "UNKNOWN"
    return "PASS" if evidence["pr_required"] and evidence["review_required"] else "FAIL"
