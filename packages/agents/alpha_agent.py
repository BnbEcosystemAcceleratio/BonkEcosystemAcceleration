import asyncio, json, argparse, time
import websockets
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
import yaml

def load_conf():
    with open("agent_config.yaml","r",encoding="utf-8") as f:
        return yaml.safe_load(f)

def gen_fake_bars(n=500):
    price = 1.0 + np.cumsum(np.random.randn(n) * 0.001)
    df = pd.DataFrame({
        "close": price,
        "open": price + np.random.randn(n)*0.0005,
        "high": price + np.abs(np.random.randn(n)*0.001),
        "low":  price - np.abs(np.random.randn(n)*0.001),
        "ts": pd.date_range(end=pd.Timestamp.utcnow(), periods=n, freq="min")
    })
    return df

def ta_rsi(close, period=14):
    delta = close.diff()
    up = delta.clip(lower=0).ewm(alpha=1/period).mean()
    down = (-delta.clip(upper=0)).ewm(alpha=1/period).mean()
    rs = up / (down + 1e-12)
    return 100 - (100 / (1 + rs))

def add_features(df):
    df["ret1"] = df["close"].pct_change().fillna(0)
    df["rsi"] = ta_rsi(df["close"], 14)
    df["ema_fast"] = df["close"].ewm(span=8).mean()
    df["ema_slow"] = df["close"].ewm(span=21).mean()
    df["ema_cross"] = (df["ema_fast"] > df["ema_slow"]).astype(int)
    df["vol"] = df["ret1"].rolling(20).std().fillna(0)
    df["y"] = (df["close"].shift(-3) > df["close"]).astype(int)
    return df.dropna()

def train_model(df):
    X = df[["rsi","ema_cross","vol","ret1"]].values
    y = df["y"].values
    m = LogisticRegression(max_iter=200)
    m.fit(X,y)
    return m

def signal_from_row(m, row):
    import numpy as np
    X = np.array([[row["rsi"], row["ema_cross"], row["vol"], row["ret1"]]])
    p = m.predict_proba(X)[0,1]
    side = "LONG" if p>0.55 else ("SHORT" if p<0.45 else "FLAT")
    return side, float(p)

async def stream_signals(ws_url, conf):
    df = gen_fake_bars()
    df = add_features(df)
    model = train_model(df)
    async with websockets.connect(conf["route"]["ws_url"]) as ws:
        while True:
            last = df.iloc[-1].copy()
            noise = np.random.randn()*0.001
            last["close"] = last["close"]*(1+noise)
            df = pd.concat([df, pd.DataFrame([last])], ignore_index=True)
            df = add_features(df)
            row = df.iloc[-1]
            side, score = signal_from_row(model, row)
            payload = {
                "type": "signal",
                "agentId": conf["agent"]["id"],
                "symbol": conf["symbol"],
                "score": score,
                "side": side,
                "risk": conf["risk"],
                "ts": int(time.time()*1000)
            }
            await ws.send(json.dumps(payload))
            print("→ signal:", payload)
            await asyncio.sleep(2)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["backtest","live"], default="backtest")
    parser.add_argument("--ws", default=None)
    args = parser.parse_args()
    conf = load_conf()
    if args.ws: conf["route"]["ws_url"] = args.ws
    if args.mode == "backtest":
        df = add_features(gen_fake_bars(1000))
        m = train_model(df)
        acc = (m.predict(df[["rsi","ema_cross","vol","ret1"]].values) == df["y"].values).mean()
        print(f"[BACKTEST] acc={acc:.3f}, samples={len(df)}")
    else:
        asyncio.run(stream_signals(conf["route"]["ws_url"], conf))
