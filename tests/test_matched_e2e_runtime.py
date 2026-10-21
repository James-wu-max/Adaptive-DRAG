import json
from pathlib import Path

from scripts.matched_e2e_runtime import CorpusReader,RequestCache,prepare_offsets


def test_byte_offsets_preserve_unicode_and_last_record(tmp_path):
    corpus=tmp_path/"corpus.jsonl"
    rows=[{"id":"a","contents":"Title\nCaf\u00e9."},{"id":"b","contents":"Other\nSecond fact."}]
    corpus.write_text("\n".join(json.dumps(r,ensure_ascii=False) for r in rows)+"\n",encoding="utf-8")
    offsets=tmp_path/"offsets.npy"
    metadata=prepare_offsets(corpus,offsets,2)
    assert metadata["count"]==2
    reader=CorpusReader(corpus,offsets)
    assert reader.get(0)==rows[0] and reader.get(1)==rows[1]
    reader.close()
    corpus.write_text(corpus.read_text()+"\n")
    try:prepare_offsets(corpus,offsets,2)
    except ValueError:pass
    else:raise AssertionError("Changed corpus must invalidate old byte offsets")


def test_request_cache_roundtrip_without_cross_key_leakage(tmp_path):
    cache=RequestCache(tmp_path/"cache.sqlite")
    assert cache.get("missing") is None
    cache.put("prompt-a",{"output":"A","total_tokens":3})
    cache.put("prompt-b",{"output":"B","total_tokens":5})
    assert cache.get("prompt-a")=={"output":"A","total_tokens":3}
    assert cache.get("prompt-b")["output"]=="B"
