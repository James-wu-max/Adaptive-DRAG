"""B3 retrieval debate. B2 supplies original sentences and the answer debate stays fixed."""
import json
import re
from .ecad_evidence import EvidenceProcessedDRAG
from .ecad_ledger import update_ledger
from .response_control import parse_json_object


def normalized(query):
    return " ".join(re.findall(r"\w+", query.casefold()))


def validate_action(action, pool, searches, ledger, gaps, question):
    op = action.get("op")
    if op == "KEEP":
        return None
    if op not in ("ADD", "REWRITE", "DELETE"):
        return "unknown_operation"
    target = action.get("target")
    rationale = action.get("why")
    if (ledger is not None and not isinstance(target,str)) or not isinstance(rationale,str) or not rationale.strip():
        return "missing_target_or_reason"
    if ledger is not None:
        unresolved = {k for k,c in ledger["claims"].items() if c["status"] != "SUPPORTED"}
        if target not in unresolved and target not in ledger["open_gaps"]:
            return "unresolved_target_required"
    if op in ("REWRITE", "DELETE"):
        old = action.get("old")
        if not isinstance(old,str) or old not in pool:
            return "unknown_old_query"
        if op=="DELETE" and len(pool)==1:
            return "last_query"
        if ledger is not None:
            if not ledger["valid"]:
                return "invalid_state_for_removal"
            cited = {e for c in ledger["claims"].values() for e in c["for"] + c["against"]}
            remaining = {e["evidence_id"] for k,v in pool.items() if k!=old for e in v["evidence"]}
            if any(e["evidence_id"] in cited - remaining for e in pool[old]["evidence"]):
                return "would_remove_unique_citation"
    if op in ("ADD","REWRITE"):
        query = action.get("query")
        if not isinstance(query,str) or not 2 <= len(query.split()) <= 32:
            return "invalid_query_length"
        if normalized(query) in searches:
            return "duplicate_query"
        if ledger is None:
            return None
        target_text = (ledger["claims"][target]["claim"] if target in ledger["claims"] else
                       " ".join(str(v) for v in gaps[target].values()))
        text = " ".join([question,target_text]+[e["title"]+" "+e["sentence"] for v in pool.values() for e in v["evidence"]])
        stop = {"the","and","are","was","who","how","for","not","can","has","had","such","which","into","missing","unknown","with","where","what","when","which","from","that","this","does","were","about","have","their","original","question","other","unknown"}
        terms = {w for w in normalized(query).split() if len(w)>2 and w not in stop}
        if not terms.intersection(normalized(text).split()):
            return "unanchored_query"
    return None


class LedgerDebateDRAG(EvidenceProcessedDRAG):
    def debate_query_pool(self, item):
        variant = getattr(self,"ecad_variant","ECAD_B3")
        pool, gap_book, gap_keys, searched = {}, {}, {}, set()
        observations, rounds, previous = [], [], {}
        def retrieve(query, focus):
            hits = self._search(query)
            docs, obs = self.inspect_hits(item, query, hits, len(observations)+1, focus)
            observations.append(obs)
            searched.add(normalized(query))
            for gap in obs["gaps"]:
                key = tuple(normalized(gap[k]) for k in ("category","target","slot","description"))
                if key not in gap_keys:
                    gid = f"G{len(gap_book)+1}"
                    gap_keys[key] = gid
                    gap_book[gid] = gap
            pool[f"Q{len(observations)}"] = {"query":query,"hits":hits,"docs":docs,"evidence":obs["evidence"]}

        def ask(phase, system, payload):
            self.phase = phase
            return self._generate_messages([{"role":"system","content":system},
                   {"role":"user","content":json.dumps(payload,ensure_ascii=False)}])

        def review(previous):
            evidence = {e["evidence_id"]:e for v in pool.values() for e in v["evidence"]}
            queries = {k:v["query"] for k,v in pool.items()}
            payload = {"question":item.question, "queries":queries, "gaps":gap_book,
                       "evidence":{k:e["title"]+": "+e["sentence"] for k,e in evidence.items()}}
            if variant=="ECAD_A1":
                index = len(rounds)
                turn = f"Pool{index}"
                self.phase = "gap_pool_review"
                decision,_ = self._s2g_judge(item,list(evidence.values()),turn)
                raw = item.output[f"S2G_Judge_Turn{turn}_Output"]
                parsed = parse_json_object(raw)
                valid = type(parsed.get("sufficient")) is bool and isinstance(parsed.get("gap items"),list)
                done = bool(evidence and valid and decision["sufficient"])
                return payload, item.output[f"S2G_Judge_Turn{turn}_InputPrompt"], raw, {
                    "claims":{}, "valid":valid, "sufficient":done, "open_gaps":[] if done else list(gap_book)}
            prompt, raw = ask("ledger_review",
                'Assess the required claims using only the listed sources. Return JSON: {"complete":true,'
                '"claims":[{"id":"C1","claim":"short proposition or subgoal","for":[],"against":[],'
                '"ambiguous":false,"fills":[],"why":"brief basis"}]}. List every necessary claim. Use exact '
                'sentence IDs for direct supporting/opposing evidence; keep both when sources conflict. '
                'fills lists gap IDs actually resolved by this claim. Preserve previous IDs and claim text. '
                'Set complete=false for missing links. Use short strings.', dict(payload, previous=previous))
            ledger = update_ledger(raw, previous, evidence, gap_book)
            return payload, prompt, raw, ledger

        retrieve(item.question, [])
        feedback = ""
        status, reason = "UNRESOLVED", "maximum_rounds"
        for turn in range(self.max_query_debate_rounds):
            payload, prompt, raw, ledger = review(previous)
            queries = payload["queries"]
            previous = ledger["claims"]
            context = dict(payload, state=ledger, previous_decision_issue=feedback)
            if variant=="ECAD_A2":
                context = {"question":item.question,"queries":queries,"evidence":payload["evidence"],
                           "previous_decision_issue":feedback}
            _, pro = ask("retrieval_proponent",
                "As proponent, name the useful queries to keep and cite the evidence for supported claims. "
                "Address remaining gaps briefly. Do not propose a new query.", context)
            _, challenger = ask("retrieval_challenger",
                'As challenger, inspect missing facts, conflicts, entity mismatch and redundancy. Offer one '
                'JSON action: {"op":"ADD|REWRITE|DELETE|KEEP","target":"G1 or C1","old":"Q1",'
                '"query":"short grounded search","why":"brief reason"}. Use an unresolved gap or claim ID. '
                'Preserve unique evidence. Use KEEP if no useful change is possible.' if variant!="ECAD_A2" else
                'As challenger, inspect the question and retrieved material. Offer one JSON action: '
                '{"op":"ADD|REWRITE|DELETE|KEEP","target":"Q1","old":"Q1","query":"short search","why":"brief reason"}. '
                'You may propose an action for any query. Use KEEP if no useful change is possible.', context)
            proposal = parse_json_object(challenger)
            _, verdict = ask("retrieval_debate",
                'Choose one action from the debate using the evidence state. P keeps the pool. C enacts the '
                'challenger proposal. Return exactly {"winner":"P"} or {"winner":"C"}.' if variant!="ECAD_A2" else
                'Choose one action from the debate using the retrieved material. P keeps the pool. C enacts the '
                'challenger proposal. Return exactly {"winner":"P"} or {"winner":"C"}.',
                dict(context,proponent=pro,challenger=challenger))
            choice = re.fullmatch(r'\s*\{\s*"winner"\s*:\s*"([PC])"\s*\}\s*',verdict)
            winner = choice.group(1) if choice else None
            item.update_output(f"QueryStage_Moderator_Round{turn}_Output",verdict)
            action = {"op":"KEEP"} if winner=="P" else proposal
            error = (validate_action(action,pool,searched,None if variant=="ECAD_A2" else ledger,gap_book,item.question)
                     if winner in ("P","C") else "invalid_verdict")
            override = False
            if (variant not in ("ECAD_A2","ECAD_A7") and not error and action.get("op")=="KEEP" and not ledger["sufficient"]
                    and proposal.get("op") in ("ADD","REWRITE")
                    and validate_action(proposal,pool,searched,ledger,gap_book,item.question) is None):
                action, override = proposal, True
            log = {"before":queries,"state":ledger,"ledger_prompt":prompt,"ledger_output":raw,
                   "proponent":pro,"challenger":challenger,"verdict":verdict,"action":action,"error":error,
                   "insufficiency_override":override}
            rounds.append(log)
            if error:
                feedback = error + ": the previous action was rejected; return a valid correction."
                log["after"] = dict(queries)
                continue
            if action["op"]=="KEEP":
                log["after"] = dict(queries)
                if variant=="ECAD_A7":
                    status = "SUFFICIENT" if ledger["sufficient"] else "UNRESOLVED"
                    reason = "query_converged_without_gate"
                    break
                if ledger["sufficient"]:
                    status,reason = "SUFFICIENT","converged_and_supported"
                    break
                feedback = ("Pool unchanged. Propose a distinct, well-formed correction if warranted." if variant=="ECAD_A2"
                            else "Pool unchanged but evidence insufficient. Propose a distinct, grounded correction.")
                continue
            feedback = ""
            if action["op"] in ("DELETE","REWRITE"):
                del pool[action["old"]]
            if action["op"] in ("ADD","REWRITE"):
                retrieve(action["query"].strip(),[gap_book[g] for g in ledger["open_gaps"]])
            log["after"] = {k:v["query"] for k,v in pool.items()}

        if not rounds or rounds[-1]["before"] != rounds[-1]["after"]:
            _, prompt, raw, ledger = review(previous)
            item.update_output("ECAD_Final_Review", {"prompt":prompt,"output":raw})
        item.update_output("ECAD_Final_Ledger", ledger)
        raw_pool = {v["query"]:v["hits"] for v in pool.values()}
        context = {v["query"]:v["docs"] for v in pool.values()}
        item.update_output("QueryStage_QueryPool",raw_pool)
        item.update_output("ECAD_Evidence_Trace",observations)
        item.update_output("ECAD_Response_Context",context)
        item.update_output("ECAD_Ledger_Rounds",rounds)
        item.update_output("ECAD_Gaps",gap_book)
        item.update_output("ECAD_Retrieval_Stop",{"status":status,"reason":reason})
        return context
