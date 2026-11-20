
# Socket-based IDS client with multiple-record testing
# and cumulative prediction statistics

import socket
import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "datasets" / "Test.csv"

test_df = pd.read_csv(DATA_PATH)

HOST = "127.0.0.1"
PORT = 5000

# Prediction summary counters
total_tests = 0
correct_predictions = 0
false_negatives = 0
false_positives = 0

print("\n========== IDS CLIENT STARTED ==========")
print("Available records:", len(test_df))
print("Enter a record index to test.")
print("Enter 'q' to quit and display the final summary.")

while True:
    user_input = input(
        f"\nEnter test record index (0-{len(test_df) - 1}) or q: "
    ).strip()

    if user_input.lower() == "q":
        break

    try:
        row_index = int(user_input)
        if not 0 <= row_index < len(test_df):
            print("ERROR: Record index is out of range.")
            continue
    except ValueError:
        print("ERROR: Enter a valid index or q.")
        continue

    record = test_df.iloc[row_index]

    # Do not send the actual labels to the IDS server
    traffic_data = record.drop(["label", "attack_type"]).to_dict()

    actual_label = int(record["label"])
    actual_type = record["attack_type"]

    try:
        # Create a new socket connection for each record
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(10)
            client.connect((HOST, PORT))

            client.sendall(
                (json.dumps(traffic_data) + "\n").encode("utf-8")
            )

            response = b""

            while b"\n" not in response:
                chunk = client.recv(4096)

                if not chunk:
                    break

                response += chunk

        if b"\n" not in response:
            print("ERROR: No complete response from the server.")
            continue

        result = json.loads(response.split(b"\n", 1)[0].decode("utf-8"))

    except (OSError, ValueError) as error:
        print("ERROR: Communication failed:", error)
        continue

    print("\n========== IDS CLASSIFICATION RESULT ==========")

    if "error" in result:
        print("Server error:", result["error"])
        continue

    try:
        predicted_label = int(result["prediction"])
        if predicted_label not in (0, 1):
            raise ValueError("Unexpected prediction label")
    except (KeyError, TypeError, ValueError) as error:
        print("ERROR: Invalid prediction response:", error)
        continue

    predicted_result = "Attack" if predicted_label == 1 else "Normal"

    print("Record index:", row_index)
    print("Predicted result:", predicted_result)
    print("Actual label:", actual_label)
    print("Actual type:", actual_type)

    # Only count successful classifications
    total_tests += 1

    if predicted_label == actual_label:
        correct_predictions += 1
        print("\nSTATUS: CORRECT PREDICTION")

    elif actual_label == 1 and predicted_label == 0:
        false_negatives += 1
        print("\nSTATUS: ATTACK MISSED - FALSE NEGATIVE")

    elif actual_label == 0 and predicted_label == 1:
        false_positives += 1
        print("\nSTATUS: FALSE ALARM - FALSE POSITIVE")

    print("\n========== PREDICTION SUMMARY ==========")
    print("Total records tested:", total_tests)
    print("Correct predictions:", correct_predictions)
    print("False negatives:", false_negatives)
    print("False positives:", false_positives)

    accuracy = (correct_predictions / total_tests) * 100
    print(f"Session accuracy: {accuracy:.2f}%")
    print("========================================")

print("\n========== FINAL IDS SUMMARY ==========")
print("Total records tested:", total_tests)
print("Correct predictions:", correct_predictions)
print("False negatives:", false_negatives)
print("False positives:", false_positives)

if total_tests > 0:
    accuracy = (correct_predictions / total_tests) * 100
    print(f"Final session accuracy: {accuracy:.2f}%")
else:
    print("No records were successfully classified.")

print("=======================================")
