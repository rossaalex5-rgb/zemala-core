import numpy as np
import json

def calculate_hurst(ts):
    if len(ts) < 100:
        return 0.0

    ts = np.array(ts, dtype=float)
    X = np.diff(ts)
    N = len(X)

    # stabile Lags: Potenzen von 2
    lags = [2**i for i in range(1, 12)]
    lags = [l for l in lags if l < N // 2]

    rs = []

    for lag in lags:
        res = []
        segments = N // lag

        for i in range(segments):
            seg = X[i*lag:(i+1)*lag]
            if len(seg) < 2:
                continue

            mean_adj = seg - np.mean(seg)
            cum_sum = np.cumsum(mean_adj)

            R = np.max(cum_sum) - np.min(cum_sum)
            S = np.std(seg)

            if S > 0:
                res.append(R / S)

        if res:
            rs.append(np.mean(res))

    if len(rs) < 2:
        return 0.5

    log_lags = np.log(lags[:len(rs)])
    log_rs = np.log(rs)

    slope, intercept = np.polyfit(log_lags, log_rs, 1)
    return slope

def load_timestamps(path):
    data = []
    with open(path, "r") as f:
        for line in f:
            if '"timestamp"' in line:
                entry = json.loads(line)
                try:
                    data.append(float(entry["timestamp"]))
                except:
                    pass
    return data

if __name__ == "__main__":
    path = "/data/data/com.termux/files/home/_neumann_nexus_kette.jsonl"
    ts = load_timestamps(path)

    if len(ts) < 100:
        print(f"ERROR: Zu wenig Daten ({len(ts)}/100)")
    else:
        h = calculate_hurst(ts)
        print(f"HURST_RESULT: {h:.4f}")
