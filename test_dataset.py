import pandas as pd  # type: ignore[reportMissingModuleSource]

# Load the training dataset
train_data = pd.read_csv("datasets/Train.csv")

# Load the testing dataset
test_data = pd.read_csv("datasets/Test.csv")

# Display dataset information
print("TRAINING DATASET")
print("Shape:", train_data.shape)
print(train_data.head())

print("\nTESTING DATASET")
print("Shape:", test_data.shape)
print(test_data.head())

# Check missing values
print("\nMissing values in training data:")
print(train_data.isnull().sum().sum())

print("\nMissing values in testing data:")
print(test_data.isnull().sum().sum())