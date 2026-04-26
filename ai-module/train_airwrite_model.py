import argparse

from airwrite_model import AirWriteModelManager


def main():
    parser = argparse.ArgumentParser(description="Train CNN model for air-writing recognition.")
    parser.add_argument("--output", default="models/airwrite_model.h5", help="Path to save trained .h5 model")
    parser.add_argument("--epochs", type=int, default=4, help="Training epochs")
    args = parser.parse_args()

    manager = AirWriteModelManager(model_path=args.output)
    manager.train_and_save(epochs=args.epochs)


if __name__ == "__main__":
    main()
