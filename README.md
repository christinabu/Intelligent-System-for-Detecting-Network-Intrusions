# Intelligent System for Detecting Network Intrusions

**CST4545 – Programming, Systems and Networks for Modern Computing**

This project explores network intrusion detection using machine learning and a PyTorch neural network. It includes dataset analysis, model training and evaluation, and a Python TCP socket prototype that classifies network traffic as **Attack** or **Normal**.

## 1. Project layout

Place these files in the project directory:

```text
Intelligent-System-for-Detecting-Network-Intrusions/
├── datasets/
│   ├── Train.csv
│   └── Test.csv
├── models/
│   └── decision_tree_model.pkl
├── notebooks/
│   ├── data_exploration.ipynb
│   ├── machine_learning.ipynb
│   └── neural_network.ipynb
├── results/
│   ├── graphs/
│   └── ... model evaluation CSV files
├── src/
│   ├── server.py
│   ├── client.py
│   ├── random_client_1.py
│   └── random_client_10.py
├── test_dataset.py
├── requirements.txt
└── README.md
```

The exact `results/` contents may vary. The trained model file and test dataset are **required** to run the socket demonstration. If your main `src/client.py` has not yet been replaced with the latest 10-record summary version, it may still be the older interactive client.

## 2. Requirements

- Python with a compatible version of scikit-learn for the saved model.
- Packages used by the project include `pandas`, `numpy`, `scikit-learn`, `joblib`, `matplotlib`, `seaborn`, `torch`, and Jupyter tools.
- Run commands from the **project root**, not from inside `src/`.

**Model compatibility:** The supplied Decision Tree model previously reported that it was saved using scikit-learn **1.9.1**. When using this model, the environment should match its scikit-learn version and have compatible dependencies. A different installed version can trigger `InconsistentVersionWarning` or cause incorrect results. Do not simply suppress that warning. Only load model files from trusted sources.

### Activate the existing environment (macOS / Linux)

From the project folder, activate your working `.venv_new` environment:

```bash
source .venv_new/bin/activate
python --version
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

If you do not have a `requirements.txt`, install the core demonstration dependencies:

```bash
python -m pip install pandas numpy joblib scikit-learn
```

Make sure the scikit-learn version is compatible with the saved model; an unpinned installation is **not** guaranteed to match. Verify it with:

```bash
python -c "import sklearn, pandas, joblib; print('scikit-learn:', sklearn.__version__)"
```

If the activated environment does not provide `python`, use its interpreter directly, such as `.venv/bin/python3` or `.venv_new/bin/python`.

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 3. Run the IDS socket demonstration

The server and client must run in **separate terminals**. Both use `127.0.0.1` (your own computer) and TCP port `5000`.

### Terminal 1 — start the server

Open a terminal in the project root, activate your working virtual environment, then run:

```bash
source .venv_new/bin/activate
python src/server.py
```

Expected output:

```text
IDS Server is running on 127.0.0.1:5000
Waiting for client connections...
```

Leave this terminal open while testing. The server loads `models/decision_tree_model.pkl`, waits for a client, converts each received JSON record to a pandas DataFrame, runs the model, and returns a JSON classification.

### Terminal 2 — run the main client

Open another terminal in the same project root and activate the **same** environment:

```bash
source .venv_new/bin/activate
python src/client.py
```

In the **latest 10-record summary version**, the client automatically chooses ten **different random test records** and sends their features one at a time. No index entry is required.

Example from the latest demonstrated 10-record client (IDs and results change on each run):

```text
================NETWORK INTRUSION DETECTION SYSTEM================

Sending 10 records from test dataset to IDS server...

Records Selected: 7302, 7553, 888, 9067, 21168, 9752, 2463, 19028, 14721, 14731

FINAL DETECTION: ATTACK SPOTTED
WARNING: Suspicious network activity detected on record IDs:
7302, 888

----------------------------------------
CLASSIFICATION RESULTS
----------------------------------------
ID       Actual     Predicted
----------------------------------------
7302     Attack     Attack
7553     Normal     Normal
888      Attack     Attack
9067     Attack     Normal
21168    Normal     Normal
9752     Attack     Normal
2463     Normal     Normal
19028    Attack     Normal
14721    Normal     Normal
14731    Normal     Normal

----------------------------------------
PREDICTION SUMMARY
----------------------------------------
Records successfully classified: 10
Correct predictions:           7
Incorrect predictions:         3
Attack Detected:               2
Actual Attack:                 5
========================================
```

The **Actual** column comes from `Test.csv` and is used only by the client for verification. The **Predicted** column comes from the server's trained Decision Tree. Here the model predicted two attacks, but five records were actually attacks, so three attacks were missed. The ten selected IDs and the counts will vary on subsequent runs because selection is random.

If your `src/client.py` still prints the older one-line summary or asks for an index, it is not the updated classification-table version shown above. The latest demonstration output requires the version with per-record Actual/Predicted columns and a prediction summary.

### Stop the server

Press **Ctrl+C** in the server terminal.

## 4. Notebooks and evaluation

The notebooks contain the development stages:

- `notebooks/data_exploration.ipynb` — dataset inspection, distributions, visualizations and correlation analysis.
- `notebooks/machine_learning.ipynb` — traditional machine learning models and evaluation.
- `notebooks/neural_network.ipynb` — PyTorch model training and evaluation.

To open them in Jupyter, if installed:

```bash
jupyter lab
```

Open the notebooks from the browser or in VS Code with the Jupyter extension. Training/evaluation workflows may regenerate results and take longer than the socket demonstration; **you do not need to retrain** to run the existing server if the saved model is present.

Previously recorded test-set results:

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Decision Tree | 79.93% | 95.85% | 67.67% | 79.33% |
| Random Forest | 77.84% | 96.90% | 63.09% | 76.42% |
| Neural Network | 78.96% | 92.97% | 68.20% | 78.68% |

These were recorded for the existing evaluation dataset, not the random ten-record demonstration.

## 5. How the prototype works

1. The client loads `datasets/Test.csv` and selects records.
2. The client removes the ground-truth label and attack-type fields before sending the record.
3. The client sends a JSON object followed by a newline over a local TCP socket.
4. The server reads the JSON, converts it to a DataFrame, and calls the saved Decision Tree pipeline's `predict()` method.
5. The server sends back a JSON response with `prediction` (`0` = Normal, `1` = Attack) and `result`.
6. The client displays the requested results and detection summary.

This is a **simulation using saved test records**, not live packet capture or a production network monitor.

## 6. Coursework demonstration note

For a simple live demonstration, show Terminal 1 running `server.py` and Terminal 2 running `client.py`, then explain how a test record travels over the socket to the saved Decision Tree and back. The experimental model metrics come from the test-set evaluation, while each client run demonstrates socket communication and predictions on selected records.
