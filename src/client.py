import socket
import json
import random
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "datasets" / "Test.csv"

HOST = "127.0.0.1"
PORT = 5000

test_df = pd.read_csv(DATA_PATH)
random_indices = random.sample(range(len(test_df)), 10)

attack_count = 0
attack_indices = []
successful_count = 0
correct_count = 0
actual_attack_count = 0
classification_results = []

print("\n\n===============NETWORK INTRUSION DETECTION SYSTEM===================")
print("\nSending 10 records from test dataset to IDS server...\n")
print("Records Selected:", ", ".join(str(index) for index in random_indices))

for row_index in random_indices:
    record = test_df.iloc[row_index]
    actual = int(record["label"])
    if actual == 1:
        actual_attack_count += 1
    actual_text = "Attack" if actual == 1 else "Normal"
    traffic_data = record.drop(["label", "attack_type"]).to_dict()

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(10)
            client.connect((HOST, PORT))
            client.sendall((json.dumps(traffic_data) + "\n").encode("utf-8"))

            response = b""
            while b"\n" not in response:
                chunk = client.recv(4096)
                if not chunk:
                    break
                response += chunk

        if b"\n" not in response:
            raise ConnectionError("Incomplete response from IDS server")

        result = json.loads(response.split(b"\n", 1)[0].decode("utf-8"))
        if "error" in result:
            raise ValueError(result["error"])

        prediction = int(result["prediction"])
        if prediction not in (0, 1):
            raise ValueError("Invalid prediction received")

        successful_count += 1
        predicted_text = "Attack" if prediction == 1 else "Normal"

        if prediction == actual:
            correct_count += 1

        if prediction == 1:
            attack_count += 1
            attack_indices.append(row_index)

        classification_results.append((row_index, actual_text, predicted_text))

    except (OSError, ValueError, KeyError, TypeError) as error:
        classification_results.append((row_index, "ERROR", actual_text))
        print(f"Unable to classify record {row_index}: {error}")

if attack_count > 0:
    print("\nFINAL DETECTION: ATTACK SPOTTED")
    print("WARNING: Suspicious network activity detected on record IDs:")
    print(", ".join(map(str, attack_indices)))
elif successful_count == 10:
    print("\nFINAL DETECTION: NORMAL")
    print("STATUS: Normal network activity detected.")
else:
    print("\nFINAL DETECTION: INCOMPLETE")
    print("STATUS: No attacks detected in successful classifications; some records failed.")

print("\n------------------------------------")
print("CLASSIFICATION RESULTS")
print("--------------------------------------")
print(f"{'ID':<10} {'Actual':<13} {'Predicted'}")
print("--------------------------------------")
for row_index, actual_text, predicted_text in classification_results:
    print(f"{row_index:<10} {actual_text:<13} {predicted_text}")

print("\n------------------------------------")
print("PREDICTION SUMMARY")
print("---------------------------------------")
print(f"Records successfully classified: {successful_count}")
print(f"Correct predictions:           {correct_count}")
print(f"Incorrect predictions:         {successful_count - correct_count}")
print(f"Attack Detected:               {attack_count}")
print(f"Actual Attack:                 {actual_attack_count}")
print("\n=====================================================================")
