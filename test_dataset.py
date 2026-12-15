import pandas as pd

train_data = pd.read_csv("datasets/Train.csv")

test_data = pd.read_csv("datasets/Test.csv")

print("TRAINING DATASET")
print("Shape:", train_data.shape)
print(train_data.head())

print("\nTESTING DATASET")
print("Shape:", test_data.shape)
print(test_data.head())

print("\nMissing values in training data:")
print(train_data.isnull().sum().sum())

print("\nMissing values in testing data:")
print(test_data.isnull().sum().sum())
