import os, json, time, socket
from collections import deque
import numpy as np
from sklearn.ensemble import IsolationForest

SOCKET_PATH = "/tmp/log_anomaly.sock"
ALERTS_FILE = "../logs/alerts.jsonl"

def train_baseline_model():
    rng = np.random.RandomState(42)
    normal_failed = rng.choice([0, 1], size=300, p=[0.95, 0.05])
    normal_lengths = rng.normal(loc=75, scale=15, size=300).clip(30, 140)
    normal_velocity = rng.randint(1, 6, size=300)
    X_train = np.column_stack((normal_failed, normal_lengths, normal_velocity))
    model = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
    model.fit(X_train)
    print("[ML] Isolation Forest model ready.")
    return model

def start_server():
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)

    model = train_baseline_model()
    recent_timestamps = deque()

    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(SOCKET_PATH)
    server.listen(1)
    print(f"[ML] Listening on {SOCKET_PATH}...")

    conn, _ = server.accept()
    print("[ML] C++ collector connected!")

    buffer = ""
    with open(ALERTS_FILE, "a") as alert_log:
        while True:
            data = conn.recv(4096)
            if not data: break
            buffer += data.decode("utf-8")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line.strip(): continue
                
                event = json.loads(line)
                now = time.time()
                recent_timestamps.append(now)

                while recent_timestamps and (now - recent_timestamps[0] > 5.0):
                    recent_timestamps.popleft()
                velocity = len(recent_timestamps)

                features = np.array([[event["is_failed"], event["length"], velocity]])
                prediction = model.predict(features)[0]
                score = float(model.decision_function(features)[0])

                is_anomaly = bool(prediction == -1 or (event["is_failed"] == 1 and velocity > 8))
                event["velocity"] = velocity
                event["anomaly_score"] = round(score, 4)
                event["is_anomaly"] = is_anomaly
                event["timestamp"] = time.strftime("%H:%M:%S")

                status = "🚨 ANOMALY" if is_anomaly else "✅ NORMAL"
                print(f"{status} | Vel: {velocity}/5s | Score: {event['anomaly_score']} | {event['raw'][:60]}")

                alert_log.write(json.dumps(event) + "\n")
                alert_log.flush()

if __name__ == "__main__":
    start_server()
