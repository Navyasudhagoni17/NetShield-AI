"""
Generates synthetic network flow records styled after the CICIDS2017 / UNSW-NB15
feature sets referenced in the project brief (flow duration, byte counts,
connection counts, error rates, etc).

Real CICIDS2017/UNSW-NB15 CSVs are multiple GB and require manual download from
their official sources (UNB / UNSW). This generator lets the whole pipeline
(training + inference + demo) run end-to-end without that download, while
keeping the exact same feature schema -- swap in the real CSVs later by
loading them into the same columns.
"""
import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "duration", "src_bytes", "dst_bytes", "packet_count",
    "flow_rate", "count", "srv_count", "error_rate",
]

ATTACK_TYPES = ["Normal", "DoS", "PortScan", "BruteForce", "Botnet"]

PROTOCOLS = ["TCP", "UDP", "ICMP"]
rng = np.random.default_rng(42)


def _random_ip():
    return f"{rng.integers(10, 223)}.{rng.integers(0, 255)}.{rng.integers(0, 255)}.{rng.integers(1, 254)}"


def generate_normal(n):
    return pd.DataFrame({
        "duration": rng.exponential(2.0, n),
        "src_bytes": rng.normal(500, 150, n).clip(20, None),
        "dst_bytes": rng.normal(700, 200, n).clip(20, None),
        "packet_count": rng.poisson(12, n).clip(1, None),
        "flow_rate": rng.normal(30, 10, n).clip(1, None),
        "count": rng.integers(1, 6, n),
        "srv_count": rng.integers(1, 6, n),
        "error_rate": rng.beta(1, 20, n),
        "label": "Normal",
    })


def generate_dos(n):
    return pd.DataFrame({
        "duration": rng.exponential(0.2, n),
        "src_bytes": rng.normal(60, 20, n).clip(5, None),
        "dst_bytes": rng.normal(10, 5, n).clip(0, None),
        "packet_count": rng.poisson(400, n).clip(50, None),
        "flow_rate": rng.normal(900, 200, n).clip(200, None),
        "count": rng.integers(80, 400, n),
        "srv_count": rng.integers(80, 400, n),
        "error_rate": rng.beta(6, 4, n),
        "label": "DoS",
    })


def generate_portscan(n):
    return pd.DataFrame({
        "duration": rng.exponential(0.05, n),
        "src_bytes": rng.normal(40, 10, n).clip(1, None),
        "dst_bytes": rng.normal(2, 2, n).clip(0, None),
        "packet_count": rng.poisson(3, n).clip(1, None),
        "flow_rate": rng.normal(300, 100, n).clip(50, None),
        "count": rng.integers(50, 500, n),
        "srv_count": rng.integers(1, 5, n),
        "error_rate": rng.beta(8, 2, n),
        "label": "PortScan",
    })


def generate_bruteforce(n):
    return pd.DataFrame({
        "duration": rng.exponential(1.0, n),
        "src_bytes": rng.normal(120, 30, n).clip(10, None),
        "dst_bytes": rng.normal(80, 20, n).clip(5, None),
        "packet_count": rng.poisson(20, n).clip(2, None),
        "flow_rate": rng.normal(120, 40, n).clip(20, None),
        "count": rng.integers(20, 150, n),
        "srv_count": rng.integers(20, 150, n),
        "error_rate": rng.beta(5, 5, n),
        "label": "BruteForce",
    })


def generate_botnet(n):
    return pd.DataFrame({
        "duration": rng.exponential(5.0, n),
        "src_bytes": rng.normal(200, 60, n).clip(10, None),
        "dst_bytes": rng.normal(200, 60, n).clip(10, None),
        "packet_count": rng.poisson(15, n).clip(1, None),
        "flow_rate": rng.normal(60, 25, n).clip(5, None),
        "count": rng.integers(5, 40, n),
        "srv_count": rng.integers(5, 40, n),
        "error_rate": rng.beta(2, 8, n),
        "label": "Botnet",
    })


def generate_dataset(n_total: int = 6000, attack_ratio: float = 0.35) -> pd.DataFrame:
    n_attack = int(n_total * attack_ratio)
    n_normal = n_total - n_attack
    per_attack = max(1, n_attack // 4)

    frames = [
        generate_normal(n_normal),
        generate_dos(per_attack),
        generate_portscan(per_attack),
        generate_bruteforce(per_attack),
        generate_botnet(per_attack),
    ]
    df = pd.concat(frames, ignore_index=True)
    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)

    df["src_ip"] = [_random_ip() for _ in range(len(df))]
    df["dst_ip"] = [_random_ip() for _ in range(len(df))]
    df["src_port"] = rng.integers(1024, 65535, len(df))
    df["dst_port"] = rng.choice([80, 443, 22, 21, 53, 3389, 8080], len(df))
    df["protocol"] = rng.choice(PROTOCOLS, len(df), p=[0.7, 0.25, 0.05])

    return df


def generate_live_batch(n: int = 25, attack_ratio: float = 0.3) -> pd.DataFrame:
    """Used by the /traffic/simulate endpoint to mimic a live capture feed."""
    return generate_dataset(n_total=n, attack_ratio=attack_ratio)


if __name__ == "__main__":
    data = generate_dataset()
    print(data["label"].value_counts())
    print(data.head())
