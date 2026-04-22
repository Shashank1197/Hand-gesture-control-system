import argparse
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report


def load_dataset(path):
    data = np.load(path, allow_pickle=True)
    return data["X"], data["y"]


def main():
    parser = argparse.ArgumentParser(description="Train custom hand gesture model")
    parser.add_argument("--dataset", default="data/gesture_dataset.npz", help="Path to dataset npz file")
    parser.add_argument("--output", default="models/gesture_model.pkl", help="Model output path")
    args = parser.parse_args()

    X, y = load_dataset(args.dataset)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = RandomForestClassifier(n_estimators=120, max_depth=16, random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    print(classification_report(y_test, preds))

    joblib.dump(model, args.output)
    print(f"Model saved at {args.output}")


if __name__ == "__main__":
    main()
