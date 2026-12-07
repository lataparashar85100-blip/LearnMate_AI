import pandas as pd

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Load training dataset
data = pd.read_csv("student_data.csv")

# Select input features
X = data[
    ["Attempts", "Average_Score", "Practice_Hours"]
]

# Output label
y = data["Learning_Level"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.375,
    random_state=42,
    stratify=y
)

# Train model
model = DecisionTreeClassifier(
    max_depth=3,
    random_state=42
)

model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    predictions
)

def predict_level(attempts, score, hours):

    student = pd.DataFrame(
        [[attempts, score, hours]],
        columns=[
            "Attempts",
            "Average_Score",
            "Practice_Hours"
        ]
    )

    prediction = model.predict(student)

    return prediction[0]