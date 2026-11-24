"""Validate claim states against immutable B2 sentence pointers."""

from .response_control import parse_json_object


def update_ledger(output, previous, evidence, gaps):
    parsed = parse_json_object(output)
    claims = {k: dict(v) for k, v in previous.items()}
    seen = set()
    rows = parsed.get("claims")
    valid = isinstance(rows, list) and bool(rows) and type(parsed.get("complete")) is bool
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            valid = False
            continue
        cid, claim, why = (row.get(k) for k in ("id", "claim", "why"))
        if (not isinstance(cid, str) or not cid.startswith("C") or not cid[1:].isdigit()
                or cid in seen or not isinstance(claim, str) or not claim.strip()
                or not isinstance(why, str) or not why.strip()):
            valid = False
            continue
        seen.add(cid)
        old = previous.get(cid)
        if old and old["claim"] != claim:
            valid = False
            continue
        if any(not isinstance(row.get(k), list) or any(not isinstance(v, str) or v not in allowed
               for v in row[k]) for k, allowed in (("for", evidence), ("against", evidence), ("fills", gaps))):
            valid = False
            continue
        pro = set(row["for"]) | set(old["for"] if old else [])
        con = set(row["against"]) | set(old["against"] if old else [])
        if (pro | con) - evidence.keys() or type(row.get("ambiguous")) is not bool:
            valid = False
            continue
        ambiguous = row["ambiguous"] or bool(pro and con)
        status = ("AMBIGUOUS" if ambiguous else "SUPPORTED" if pro else "CONTRADICTED" if con else "UNKNOWN")
        filled = (set(row["fills"]) | set(old["fills"] if old else [])) if status == "SUPPORTED" else set()
        claims[cid] = {"claim":claim,"status":status,"for":sorted(pro),"against":sorted(con),
                       "why":why,"fills":sorted(filled)}
    valid = valid and set(previous) <= seen
    resolved = {g for c in claims.values() if c["status"] == "SUPPORTED" for g in c["fills"]}
    opened = sorted(set(gaps) - resolved)
    sufficient = bool(valid and parsed.get("complete") and claims and not opened
                      and all(c["status"] == "SUPPORTED" for c in claims.values()))
    return {"claims":claims, "open_gaps":opened, "valid":bool(valid), "sufficient":sufficient}
