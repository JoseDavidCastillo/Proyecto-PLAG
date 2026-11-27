"""Carga del feed real abuse.ch Feodo Tracker (C2 de botnets; snapshot en data/feodo)."""
import pandas as pd
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "data/feodo/ipblocklist_aggressive.csv"
COLS = ["first_seen_utc", "dst_ip", "dst_port", "c2_status", "last_online", "malware"]


def load_feed(path=PATH) -> pd.DataFrame:
    lines = [l for l in open(path, encoding="utf-8") if not l.startswith("#")]
    from io import StringIO
    df = pd.read_csv(StringIO("".join(lines)))
    df["dst_port"] = df["dst_port"].astype(int)
    return df


def sample_stratified(df, per_family=8, seed=0):
    """Devuelve (muestra de test con per_family filas por familia, resto como train)."""
    idx = []
    for _, g in df.groupby("malware"):
        idx += list(g.sample(min(per_family, len(g)), random_state=seed).index)
    test = df.loc[idx].sample(frac=1, random_state=seed)
    return test.reset_index(drop=True), df.drop(index=idx).reset_index(drop=True)
