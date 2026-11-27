import json
from cti_lab.baseline import extract_baseline
from cti_lab.extract import extract_llm
from cti_lab.evaluate import evaluate


def test_baseline_runs_and_scores():
    _, summ = evaluate(extract_baseline, "baseline")
    assert summ.loc["cves", "recall"] == 1.0
    assert summ.loc["hashes", "recall"] == 1.0


def test_llm_retry_with_fake_chat():
    calls = []
    def fake(msgs, **kw):
        calls.append(1)
        return "no json" if len(calls) == 1 else '{"ips":["1.2.3.4"],"severity":"high"}'
    r = extract_llm("x", chat_fn=fake)
    assert r.ips == ["1.2.3.4"] and len(calls) == 2


def test_feed_experiments_with_fake_llm():
    from cti_lab import attribution, brief
    fake = lambda msgs, **kw: '{"family": "QakBot"}'
    r = attribution.run(chat_fn=fake, per_family=2)
    assert 0 <= r["llm_zero"] <= 1 and r["n_test"] == 14
    b = brief.run(chat_fn=lambda m, **kw: "IP 1.1.1.1 es QakBot", n=5)
    assert b["ips_invented"] == 1


def test_hybrid_falls_back_to_regex():
    from cti_lab.hybrid import extract_hybrid
    def boom(msgs, **kw): return "nope"
    r = extract_hybrid("C2 en 8.8.8.8 y 10.0.0.1 CVE-2024-0001", chat_fn=boom, retries=0)
    assert r.ips == ["8.8.8.8"] and r.cves == ["CVE-2024-0001"]


def test_ttp_with_fake_llm():
    from cti_lab import ttp
    fake = lambda msgs, **kw: '{"tactic": "discovery", "technique_id": "T1016"}'
    r = ttp.run(chat_fn=fake, n=20)
    assert r["n_test"] == 20 and 0 <= r["tactic"]["tfidf_svm"] <= 1
