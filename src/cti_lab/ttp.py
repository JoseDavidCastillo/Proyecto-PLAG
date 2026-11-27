"""Experimento C (datos reales): mapeo de procedimientos CTI a MITRE ATT&CK.
Dataset: ~16k ejemplos reales de MITRE ATT&CK (data/attack/procedures.jsonl; ver scripts/prepare_attack.py).
Tareas: (1) predecir la TÁCTICA (15 clases; acierto si está entre las tácticas de la técnica),
        (2) predecir el ID de TÉCNICA (T####; acierto en padre y exacto).
Métodos: mayoría, TF-IDF+SVM lineal (entrenado con el resto) y LLM zero-shot / few-shot.
Aviso: ATT&CK es público y probablemente parte del entrenamiento de los LLM (posible contaminación)."""
import json, re
from collections import Counter
from pathlib import Path
import pandas as pd
from .llm import chat, DEFAULT_MODEL

PATH = Path(__file__).resolve().parents[2] / "data/attack/procedures.jsonl"
# ATT&CK v19: "defense-evasion" se dividió en "stealth" y "defense-impairment" (15 tácticas)
TACTICS = ["reconnaissance", "resource-development", "initial-access", "execution", "persistence",
           "privilege-escalation", "stealth", "defense-impairment", "credential-access", "discovery",
           "lateral-movement", "collection", "command-and-control", "exfiltration", "impact"]
TACTIC_HINT = ("stealth = ocultarse/evadir detección (antes parte de defense-evasion: ofuscación, masquerading, "
               "borrar rastros); defense-impairment = desactivar o degradar defensas (antivirus, logs, firewall).")


def load():
    return pd.DataFrame([json.loads(l) for l in open(PATH, encoding="utf-8")])


def split(df, n=100, seed=0):
    test = df.sample(n, random_state=seed)
    return test.reset_index(drop=True), df.drop(test.index).reset_index(drop=True)


def _json_field(raw, key):
    try:
        return str(json.loads(re.search(r"\{.*\}", raw, re.S).group(0))[key])
    except Exception:
        return raw


def tactic_msgs(text, shots=()):
    sys = ("Eres analista CTI experto en MITRE ATT&CK. Clasifica el comportamiento descrito en UNA táctica de: "
           + ", ".join(TACTICS) + ". " + TACTIC_HINT + ' Responde SOLO JSON: {"tactic": "<táctica>"}')
    m = [{"role": "system", "content": sys}]
    for s in shots:
        m += [{"role": "user", "content": s.text}, {"role": "assistant", "content": json.dumps({"tactic": s.tactics[0]})}]
    return m + [{"role": "user", "content": text}]


def technique_msgs(text):
    sys = ("Eres analista CTI experto en MITRE ATT&CK. Indica el ID de técnica ATT&CK (T####, opcionalmente .###) "
           'que mejor corresponde al comportamiento. Responde SOLO JSON: {"technique_id": "T####"}')
    return [{"role": "system", "content": sys}, {"role": "user", "content": text}]


def parse_tactic(raw):
    v = _json_field(raw, "tactic").lower().replace(" ", "-").replace("_", "-")
    return next((t for t in TACTICS if t in v), "INVALID")


def parse_tid(raw):
    m = re.search(r"T\d{4}(?:\.\d{3})?", _json_field(raw, "technique_id"))
    return m.group(0) if m else "INVALID"


def ml_baselines(train, test):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.svm import LinearSVC as LogisticRegression
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    X = vec.fit_transform(train.text); Xt = vec.transform(test.text)
    # tácticas: expansión multi-etiqueta
    rows = [(i, t) for i, ts in enumerate(train.tactics) for t in ts]
    Xe = X[[i for i, _ in rows]]
    clf = LogisticRegression().fit(Xe, [t for _, t in rows])
    tac = list(clf.predict(Xt))
    tid = list(LogisticRegression().fit(X, train.parent).predict(Xt))
    return tac, tid


def run(model=DEFAULT_MODEL, n=100, seed=0, chat_fn=chat, shots_n=8):
    df = load(); test, train = split(df, n, seed)
    maj_t = Counter(t for ts in train.tactics for t in ts).most_common(1)[0][0]
    maj_p = train.parent.value_counts().idxmax()
    ml_tac, ml_tid = ml_baselines(train, test)
    shots = list(train.sample(shots_n, random_state=seed).itertuples())
    llm_z, llm_f, llm_id = [], [], []
    for i, r in enumerate(test.itertuples()):
        if i % 5 == 0:
            print(f"  {model}: caso {i}/{len(test)}", flush=True)
        llm_z.append(parse_tactic(chat_fn(tactic_msgs(r.text), model=model, json_mode=True)))
        llm_f.append(parse_tactic(chat_fn(tactic_msgs(r.text, shots), model=model, json_mode=True)))
        llm_id.append(parse_tid(chat_fn(technique_msgs(r.text), model=model, json_mode=True)))
    acc = lambda preds: sum(p in ts for p, ts in zip(preds, test.tactics)) / len(test)
    return {
        "n_test": len(test),
        "tactic": {"majority": acc([maj_t] * len(test)), "tfidf_svm": acc(ml_tac),
                   "llm_zero": acc(llm_z), "llm_few": acc(llm_f)},
        "technique_parent": {"majority": sum(maj_p == p for p in test.parent) / len(test),
                             "tfidf_svm": sum(a == b for a, b in zip(ml_tid, test.parent)) / len(test),
                             "llm_zero": sum(a.split(".")[0] == b for a, b in zip(llm_id, test.parent)) / len(test)},
        "technique_exact_llm": sum(a == b for a, b in zip(llm_id, test.technique)) / len(test),
        "invalid_rate": llm_id.count("INVALID") / len(test),
    }
