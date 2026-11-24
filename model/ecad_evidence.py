"""B2: add S2G-inspired evidence processing to the published DRAG trajectory."""
from .gap_controlled_drag import GapControlledDRAG
from .s2g_drag import _candidate_sentences


class EvidenceProcessedDRAG(GapControlledDRAG):
    def inspect_hits(self, item, query, hits, turn, gaps):
        raw_docs = getattr(self,"ecad_variant","") == "ECAD_A6"
        if raw_docs:
            candidates = []
            chosen = [{"corpus_index":h["corpus_index"],"title":h["title"],"sentence_id":None,
                       "sentence":h["contents"].partition("\n")[2],"hit":h} for h in hits]
        else:
            candidates = _candidate_sentences(hits, self.max_s2g_candidates,
                                              self.max_s2g_candidates_per_document)
            chosen = self._select_gap_evidence(item, candidates, gaps, turn) if candidates else []
        evidence = []
        documents = {}
        for row in chosen:
            doc_id = row["corpus_index"]
            sentence_id = row["sentence_id"]
            evidence.append({"evidence_id": f"D{doc_id}" if raw_docs else f"{doc_id}:S{sentence_id}", "doc_id": doc_id,
                             "sentence_id": sentence_id, "title": row["title"], "sentence": row["sentence"]})
            if doc_id not in documents:
                documents[doc_id] = dict(row["hit"], contents=row["title"])
            documents[doc_id]["contents"] += "\n" + row["sentence"]
        self.phase = "evidence_sufficiency"
        decision, forced = self._s2g_judge(item, evidence, turn)
        gaps = [dict(g, subgoal=g["description"] or " ".join([g["target"],g["slot"]]).strip()
                     or item.question) for g in decision["gap_items"]]
        trace = {"turn":turn, "query":query, "candidate_sentences":len(candidates),
                      "evidence":evidence, "sufficient":decision["sufficient"], "gaps":gaps,
                      "forced_insufficient_empty_context":forced}
        return list(documents.values()), trace

    def evidence_query_pool(self, item, run_original_pool):
        trace, selected_by_query, gaps = [], {}, []
        search = self._search

        def search_with_evidence(query):
            nonlocal gaps
            hits = search(query)
            turn = len(trace) + 1
            documents, observation = self.inspect_hits(item, query, hits, turn, gaps)
            trace.append(observation)
            gaps = observation["gaps"]
            selected_by_query[query.strip()] = documents
            self.phase = "retrieval_debate"
            return hits

        self._search = search_with_evidence
        try:
            raw_pool = run_original_pool()
        finally:
            self._search = search
        item.update_output("ECAD_Evidence_Trace", trace)
        context = {q: selected_by_query[q.strip()] for q in raw_pool}
        item.update_output("ECAD_Response_Context", context)
        return context
