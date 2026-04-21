from pathlib import Path

import pandas as pd

try:
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
except ImportError:
    accuracy_score = None
    classification_report = None
    confusion_matrix = None
    LogisticRegression = None
    train_test_split = None


DATASET_NAME = "credit_risk_dataset.csv"

PREFERRED_DATASET_PATHS = [
    Path(__file__).resolve().with_name(DATASET_NAME),
    Path.home() / "OneDrive" / "Desktop" / DATASET_NAME,
]


def _find_dataset_path():
    for candidate in PREFERRED_DATASET_PATHS:
        if candidate.exists():
            return candidate
    return None


def _normalize_dataset(df):
    df = df.rename(columns={
        "person_age": "age",
        "person_income": "income",
        "loan_status": "risk",
    })
    df["debt"] = df["loan_percent_income"] * df["income"]
    return df[["income", "debt", "age", "risk"]].dropna().astype({
        "income": float,
        "debt": float,
        "age": int,
        "risk": int,
    })


def _load_training_data():
    dataset_path = _find_dataset_path()
    if dataset_path is not None:
        return _normalize_dataset(pd.read_csv(dataset_path))

    return pd.DataFrame(
        [
            {"income": 2000, "debt": 1500, "age": 22, "risk": 1},
            {"income": 3000, "debt": 900, "age": 29, "risk": 0},
            {"income": 4500, "debt": 2800, "age": 35, "risk": 1},
            {"income": 5500, "debt": 1200, "age": 41, "risk": 0},
            {"income": 7000, "debt": 1800, "age": 46, "risk": 0},
            {"income": 2500, "debt": 1700, "age": 24, "risk": 1},
            {"income": 4000, "debt": 1000, "age": 30, "risk": 0},
            {"income": 6000, "debt": 2500, "age": 38, "risk": 1},
            {"income": 3500, "debt": 800, "age": 26, "risk": 0},
            {"income": 8000, "debt": 3000, "age": 50, "risk": 1},
            {"income": 5000, "debt": 1500, "age": 33, "risk": 0},
            {"income": 2200, "debt": 1800, "age": 21, "risk": 1},
            {"income": 7500, "debt": 2000, "age": 45, "risk": 0},
            {"income": 3200, "debt": 1200, "age": 28, "risk": 0},
            {"income": 4800, "debt": 2200, "age": 36, "risk": 1},
            {"income": 6500, "debt": 1800, "age": 42, "risk": 0},
            {"income": 2800, "debt": 1900, "age": 25, "risk": 1},
            {"income": 5200, "debt": 1300, "age": 34, "risk": 0},
            {"income": 3800, "debt": 900, "age": 27, "risk": 0},
            {"income": 7200, "debt": 2600, "age": 48, "risk": 1},
        ]
    )


df = _load_training_data()
X = df[["income", "debt", "age"]]
y = df["risk"]

model = None
model_metrics = {
    "available": False,
    "message": "scikit-learn is not installed, so evaluation metrics are unavailable.",
}

if (
    LogisticRegression is not None
    and train_test_split is not None
    and accuracy_score is not None
    and classification_report is not None
    and confusion_matrix is not None
):
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.33,
            random_state=42,
            stratify=y,
        )

        evaluation_model = LogisticRegression()
        evaluation_model.fit(X_train, y_train)

        y_pred = evaluation_model.predict(X_test)
        model_metrics = {
            "available": True,
            "train_size": int(len(X_train)),
            "test_size": int(len(X_test)),
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "classification_report": classification_report(
                y_test,
                y_pred,
                output_dict=True,
                zero_division=0,
            ),
        }

        model = LogisticRegression()
        model.fit(X, y)
    except ValueError as exc:
        model_metrics = {
            "available": False,
            "message": f"Model evaluation could not be completed: {exc}",
        }
        model = LogisticRegression()
        model.fit(X, y)


def _calculate_credit_style_score(income, debt, age):
    debt_ratio = debt / income if income > 0 else 1
    affordability = max(income - debt, 0)

    score = 300
    score += max(0, 1 - min(debt_ratio, 1.2)) * 320
    score += min(income / 10000, 1) * 110
    score += min(affordability / 6000, 1) * 70
    score += max(0, min((age - 21) / 29, 1)) * 50

    return int(round(max(300, min(score, 850))))


def _calculate_blended_risk_percent(ml_risk_percent, debt_ratio, age):
    debt_component = min(debt_ratio, 1) * 100
    age_component = 12 if age < 25 else 0
    blended = (ml_risk_percent * 0.55) + (debt_component * 0.35) + (age_component * 0.10)

    return round(max(0, min(blended, 100)), 1)


def calculate_score(data):
    income = float(data.get("income", 0))
    debt = float(data.get("debt", 0))
    age = int(data.get("age", 0))
    score = _calculate_credit_style_score(income, debt, age)
    debt_ratio = debt / income if income > 0 else 1

    if model is not None:
        prediction = model.predict([[income, debt, age]])[0]
        ml_risk_percent = float(model.predict_proba([[income, debt, age]])[0][1] * 100)
        risk_percent = _calculate_blended_risk_percent(ml_risk_percent, debt_ratio, age)
    else:
        # Simple fallback when scikit-learn is unavailable.
        prediction = 1 if debt_ratio > 0.5 or age < 25 else 0
        risk_percent = min(100, round((debt_ratio * 100) + max(0, 25 - age) * 2))

        if prediction == 1:
            risk_percent = max(risk_percent, 55)

    risk = "High" if prediction == 1 else "Low"

    return score, risk, round(risk_percent, 1)


def get_model_metrics():
    return model_metrics
