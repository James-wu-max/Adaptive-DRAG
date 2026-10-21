import json
import re


ISSUE_TYPES = {
    "NONE",
    "ENTITY_AMBIGUITY",
    "EVIDENCE_INSUFFICIENCY",
    "INTER_EVIDENCE_CONTRADICTION",
    "TEMPORAL_CONFLICT",
    "SEMANTIC_DRIFT",
    "UNKNOWN",
}

ISSUE_TO_ACTION = {
    "NONE": "KEEP",
    "ENTITY_AMBIGUITY": "CONSTRAIN",
    "EVIDENCE_INSUFFICIENCY": "EXPAND",
    "INTER_EVIDENCE_CONTRADICTION": "VERIFY",
    "TEMPORAL_CONFLICT": "VERIFY",
    "SEMANTIC_DRIFT": "ROLLBACK",
    "UNKNOWN": "EXPAND",
}


def parse_retrieval_issue(output):
    match = re.search(r"\{.*\}", str(output or ""), flags=re.DOTALL)
    if not match:
        return conservative_unknown("No JSON object found")
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return conservative_unknown("Invalid JSON object")
    if not isinstance(parsed, dict):
        return conservative_unknown("Diagnostic output is not an object")

    primary_type = str(parsed.get("primary_type", "UNKNOWN")).upper()
    if primary_type not in ISSUE_TYPES:
        return conservative_unknown("Unrecognized retrieval issue type")
    action = ISSUE_TO_ACTION[primary_type]
    return {
        "primary_type": primary_type,
        "secondary_types": [
            str(value).upper()
            for value in parsed.get("secondary_types", [])
            if str(value).upper() in ISSUE_TYPES - {"NONE", "UNKNOWN"}
        ],
        "recommended_action": action,
        "continue_retrieval_debate": primary_type != "NONE",
        "reason": str(parsed.get("reason", "")),
    }


def conservative_unknown(reason):
    return {
        "primary_type": "UNKNOWN",
        "secondary_types": [],
        "recommended_action": ISSUE_TO_ACTION["UNKNOWN"],
        "continue_retrieval_debate": True,
        "reason": reason,
    }
