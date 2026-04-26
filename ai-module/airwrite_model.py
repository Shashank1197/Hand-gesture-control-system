import os
import json

import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

try:
    import tensorflow as tf
    from tensorflow import keras
except Exception as exc:  # pragma: no cover - runtime dependency guard
    raise RuntimeError(
        "TensorFlow is required for Air-Writing mode. Install with: pip install tensorflow"
    ) from exc


class AirWriteModelManager:
    """
    Manages CNN training/loading and character prediction.
    Default classes: 0-9 and A-Z (36 classes).
    """

    def __init__(self, model_path="models/airwrite_model.h5"):
        self.model_path = model_path
        self.meta_path = f"{self.model_path}.meta.json"
        self.model_version = 2
        self.label_map = [str(i) for i in range(10)] + [chr(i) for i in range(ord("A"), ord("Z") + 1)]
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        self.model = None

    def _build_model(self, num_classes):
        model = keras.Sequential(
            [
                keras.layers.Input(shape=(28, 28, 1)),
                keras.layers.Conv2D(32, (3, 3), activation="relu"),
                keras.layers.MaxPooling2D((2, 2)),
                keras.layers.Conv2D(64, (3, 3), activation="relu"),
                keras.layers.MaxPooling2D((2, 2)),
                keras.layers.Flatten(),
                keras.layers.Dense(128, activation="relu"),
                keras.layers.Dropout(0.25),
                keras.layers.Dense(num_classes, activation="softmax"),
            ]
        )
        model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        return model

    @staticmethod
    def _render_random_char(char, canvas_size=64):
        # Generate synthetic alphanumeric samples closer to air-writing strokes.
        import cv2

        img = np.zeros((canvas_size, canvas_size), dtype=np.uint8)
        font = cv2.FONT_HERSHEY_SIMPLEX
        scale = np.random.uniform(1.2, 2.0)
        thickness = int(np.random.choice([2, 3, 4, 5]))
        text_size = cv2.getTextSize(char, font, scale, thickness)[0]
        tx = int((canvas_size - text_size[0]) / 2 + np.random.randint(-5, 6))
        ty = int((canvas_size + text_size[1]) / 2 + np.random.randint(-5, 6))
        cv2.putText(img, char, (tx, ty), font, scale, 255, thickness, cv2.LINE_AA)

        angle = float(np.random.uniform(-18.0, 18.0))
        matrix = cv2.getRotationMatrix2D((canvas_size // 2, canvas_size // 2), angle, 1.0)
        img = cv2.warpAffine(img, matrix, (canvas_size, canvas_size), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        if np.random.rand() < 0.3:
            k = int(np.random.choice([3, 5]))
            img = cv2.GaussianBlur(img, (k, k), 0)
        return cv2.resize(img, (28, 28), interpolation=cv2.INTER_AREA)

    def _generate_synthetic_alnum(self, samples_per_class=450):
        images = []
        labels = []
        for idx, ch in enumerate(self.label_map):
            for _ in range(samples_per_class):
                images.append(self._render_random_char(ch))
                labels.append(idx)
        x = np.array(images, dtype=np.uint8)
        y = np.array(labels, dtype=np.int32)
        return x, y

    @staticmethod
    def _prepare_images(x):
        x = x.astype("float32") / 255.0
        if x.ndim == 3:
            x = np.expand_dims(x, axis=-1)
        return x

    def train_and_save(self, epochs=4):
        # Start with MNIST digits for robust numeric recognition.
        (mnist_x_train, mnist_y_train), (mnist_x_test, mnist_y_test) = keras.datasets.mnist.load_data()

        # Synthetic A-Z data reduces dataset mapping mismatch and better reflects drawn glyphs.
        syn_x, syn_y = self._generate_synthetic_alnum(samples_per_class=450)
        # Keep synthetic labels aligned with 0-9 + A-Z class indices.
        # MNIST digits already map to 0-9, so we merge directly.
        x_train = np.concatenate([mnist_x_train, syn_x], axis=0)
        y_train = np.concatenate([mnist_y_train, syn_y], axis=0)
        x_test = np.concatenate([mnist_x_test, syn_x[:5000]], axis=0)
        y_test = np.concatenate([mnist_y_test, syn_y[:5000]], axis=0)
        print("Training air-writing model on MNIST digits + synthetic A-Z/0-9 dataset.")

        x_train = self._prepare_images(x_train)
        x_test = self._prepare_images(x_test)

        num_classes = len(self.label_map)
        model = self._build_model(num_classes=num_classes)
        model.fit(x_train, y_train, validation_data=(x_test, y_test), epochs=epochs, batch_size=128, verbose=1)
        model.save(self.model_path)
        self._save_metadata()
        self.model = model
        print(f"Air-writing model saved at {self.model_path}")

    def _save_metadata(self):
        data = {"version": self.model_version, "labels": self.label_map}
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def _metadata_is_compatible(self):
        if not os.path.exists(self.meta_path):
            return False
        try:
            with open(self.meta_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("version") == self.model_version and data.get("labels") == self.label_map
        except Exception:
            return False

    def ensure_model(self):
        if self.model is not None:
            return
        if os.path.exists(self.model_path) and self._metadata_is_compatible():
            self.model = keras.models.load_model(self.model_path)
            return
        self.train_and_save()

    def predict(self, image_28x28):
        """
        image_28x28 expected shape: (28, 28) float or uint8.
        Returns (label, confidence).
        """
        self.ensure_model()
        img = image_28x28.astype("float32")
        if img.max() > 1.0:
            img = img / 255.0
        img = np.expand_dims(img, axis=(0, -1))
        probs = self.model.predict(img, verbose=0)[0]
        idx = int(np.argmax(probs))
        confidence = float(probs[idx])
        label = self.label_map[idx] if idx < len(self.label_map) else str(idx)
        return label, confidence
