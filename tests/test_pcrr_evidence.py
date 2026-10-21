from scripts.pcrr_core import body_sentences, reference_evidence_metrics, validate_anchored_query


def test_anchor_binding_requires_body_pointer_and_retrievable_entity():
    docs = {"D1": {"contents": '"Movie"\nThe film was directed by Alice Smith. Alice Smith was born in York.'}}
    plan = {"query": "Alice Smith birthplace", "anchor": "Alice Smith", "doc_id": "D1", "sentence_id": 0}
    result = validate_anchored_query(plan, docs)
    assert result["valid"] and result["quote"] == body_sentences(docs["D1"]["contents"])[0]
    assert result["evidence_verified"] is False
    assert not validate_anchored_query(plan | {"anchor": "Bob Jones"}, docs)["valid"]
    assert not validate_anchored_query(plan | {"query": "director birthplace"}, docs)["valid"]
    assert not validate_anchored_query(plan | {"sentence_id": 7}, docs)["valid"]
    assert not validate_anchored_query(plan, docs, ["Alice Smith birthplace"])["valid"]
    assert not validate_anchored_query(plan | {"anchor": "Movie", "query": "Movie director"}, docs)["valid"]


def test_title_match_and_partial_entity_match_do_not_establish_reference_coverage():
    record = {"gold_support_titles": ["A"], "gold_support_sentences": [
        {"title": "A", "sentence": "Alice was born in York."}]}
    hits = [{"title": "A", "corpus_index": 1}]
    result = reference_evidence_metrics(record, hits, {1: {"contents": "A\nAlice was born in London."}})
    assert result["complete_titles"] and result["complete_reference_proxy"] is False
    result = reference_evidence_metrics(record, hits, {1: {"contents": "A\nAlice was born in York."}})
    assert result["complete_reference_proxy"] is True


def test_missing_reference_pages_are_not_scored_as_complete_proofs():
    record = {"gold_support_titles": ["A", "B"], "gold_support_sentences": [
        {"title": "A", "sentence": "Alice was born in York."}]}
    hits = [{"title": "A", "corpus_index": 1}, {"title": "B", "corpus_index": 2}]
    result = reference_evidence_metrics(record, hits, {
        1: {"contents": "A\nAlice was born in York."}, 2: {"contents": "B\nOther fact."}})
    assert result["complete_titles"] and result["reference_eligible"] is False
    assert result["complete_reference_proxy"] is None


def test_reference_availability_stream_handles_escaped_titles_and_unicode(tmp_path):
    import json
    from scripts.audit_pcrr_reference_availability import scan_reference_pages
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text("\n".join(json.dumps({"contents": '"' + title + '"\n' + body}) for title, body in [
        ("Caf\u00e9", "A reference fact."), ("Other", "Unrelated.")]) + "\n", encoding="utf-8")
    docs, hits, scanned = scan_reference_pages(corpus, {"Caf\u00e9"})
    assert scanned == 2 and list(docs) == [0] and hits[0]["title"] == "Caf\u00e9"


def test_reference_availability_accepts_unquoted_corpus_titles(tmp_path):
    import json
    from scripts.audit_pcrr_reference_availability import scan_reference_pages
    corpus = tmp_path / "bare.jsonl"
    corpus.write_text(json.dumps({"contents": "Bare title\nA body fact."}) + "\n", encoding="utf-8")
    docs, hits, scanned = scan_reference_pages(corpus, {"Bare title"})
    assert scanned == 1 and len(docs) == 1 and hits[0]["title"] == "Bare title"


def test_malformed_model_pointer_is_rejected_without_crashing():
    docs = {"D1": {"contents": "Title\nAlice was born in York."}}
    result = validate_anchored_query(
        {"query": "Alice birthplace", "anchor": "Alice", "doc_id": ["D1"], "sentence_id": 0}, docs)
    assert result == {"valid": False, "reason": "invalid_pointer"}
