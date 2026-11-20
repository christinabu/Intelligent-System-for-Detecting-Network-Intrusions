# Create a socket server that receives traffic records and classifies them using the trained model

import socket
import json
import joblib
import pandas as pd
from pathlib import Path

# Load the trained Decision Tree model
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "decision_tree_model.pkl"

model = joblib.load(MODEL_PATH)

# Configure the server address and port
HOST = "127.0.0.1"
PORT = 5000

# Create and start the socket server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(5)

print(f"IDS Server is running on {HOST}:{PORT}")
print("Waiting for client connections...")

while True:
    # Accept an incoming client connection
    connection, address = server.accept()

    with connection:
        print(f"Connected to client: {address}")

        # Receive the traffic record from the client
        data = b""

        while b"\n" not in data:
            chunk = connection.recv(4096)

            if not chunk:
                break

            data += chunk

        try:
            # Convert the received JSON data into a DataFrame
            record = json.loads(data.split(b"\n", 1)[0].decode("utf-8"))
            traffic_data = pd.DataFrame([record])

            # Classify the network traffic
            prediction = int(model.predict(traffic_data)[0])

            # Convert the prediction into a readable result
            result = "Attack" if prediction == 1 else "Normal"

            # Send the prediction back to the client
            response = {
                "prediction": prediction,
                "result": result
            }

            connection.sendall((json.dumps(response) + "\n").encode("utf-8"))

            print(f"Traffic classification: {result}")

        except Exception as error:
            # Send an error message if classification fails
            response = {"error": str(error)}
            connection.sendall((json.dumps(response) + "\n").encode("utf-8"))

            print("Error:", error)