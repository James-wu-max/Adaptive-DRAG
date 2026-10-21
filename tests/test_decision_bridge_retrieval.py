from scripts.run_decision_bridge_retrieval import normalized


def test_normalized_matches_composed_and_decomposed_accents():
    assert normalized("Euromarché") == normalized("Euromarché")
    assert normalized("Alvaro Mexia") == normalized("Álvaro Mexía")
