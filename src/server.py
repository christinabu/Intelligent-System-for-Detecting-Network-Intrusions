import socket
import json
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "decision_tree_model.pkl"

model = joblib.load(MODEL_PATH)

HOST = "127.0.0.1"
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(5)

print(f"IDS Server is running on {HOST}:{PORT}")
print("Waiting for client connections...")

while True:

    connection, address = server.accept()

    with connection:
        print(f"Connected to client: {address}")

        data = b""

        while b"\n" not in data:
            chunk = connection.recv(4096)

            if not chunk:
                break

            data += chunk

        try:

            record = json.loads(data.split(b"\n", 1)[0].decode("utf-8"))
            traffic_data = pd.DataFrame([record])

            prediction = int(model.predict(traffic_data)[0])

            result = "Attack" if prediction == 1 else "Normal"

            response = {
                "prediction": prediction,
                "result": result
            }

            connection.sendall((json.dumps(response) + "\n").encode("utf-8"))

            print(f"Traffic classification: {result}")

        except Exception as error:

            response = {"error": str(error)}
            connection.sendall((json.dumps(response) + "\n").encode("utf-8"))

            print("Error:", error)
