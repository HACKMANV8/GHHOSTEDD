import json
import os
from pathlib import Path

import numpy as np
import onnxruntime as ort

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent

ENV_MODEL_PATH = Path(
    os.getenv("ENV_MODEL_PATH", BASE_DIR / "models" / "env_status_model.onnx")
)
SURVIVAL_MODEL_PATH = Path(
    os.getenv("SURVIVAL_MODEL_PATH", BASE_DIR / "models" / "survival_timer_model.onnx")
)
OUTPUT_PATH = Path(
    os.getenv(
        "PREDICTIONS_PATH",
        REPO_ROOT / "backend" / "src" / "data" / "predictions.json",
    )
)

env_session, survival_session = None, None
env_input, survival_input = None, None

try:
    if ENV_MODEL_PATH.exists():
        env_session = ort.InferenceSession(str(ENV_MODEL_PATH))
        env_input = env_session.get_inputs()[0].name
        print(f"[OK] Environment model loaded from {ENV_MODEL_PATH}")
    else:
        print(f"[WARN] Environment model not found at {ENV_MODEL_PATH}")

    if SURVIVAL_MODEL_PATH.exists():
        survival_session = ort.InferenceSession(str(SURVIVAL_MODEL_PATH))
        survival_input = survival_session.get_inputs()[0].name
        print(f"[OK] Survival model loaded from {SURVIVAL_MODEL_PATH}")
    else:
        print(f"[WARN] Survival model not found at {SURVIVAL_MODEL_PATH}")

except Exception as e:
    print(f"[WARN] Error loading ONNX models: {e}")
    print("Running fallback predictions (Safe, 400s)...")


def run_inference(mq2: float, mq7: float, mq135: float) -> dict:
    """
    Run inference using both ONNX models.

    Returns:
        {
            "env_status": ["Safe" | "Caution" | "Danger"],
            "survival_prediction": [[float(seconds)]]
        }
    """
    input_data = np.array([[mq2, mq7, mq135]], dtype=np.float32)

    # Environment classification
    if env_session:
        try:
            env_output = env_session.run(None, {env_input: input_data})
            env_raw = env_output[0][0]

            if isinstance(env_raw, (int, np.integer, float)):
                label_map = {0: "Safe", 1: "Caution", 2: "Danger"}
                env_label = label_map.get(int(env_raw), "Unknown")
            else:
                env_label = str(env_raw)
        except Exception as e:
            print(f"[ERROR] Environment model inference error: {e}")
            env_label = "Unknown"
    else:
        env_label = "Safe" if mq7 < 1000 else "Caution"

    # Survival timer prediction
    if survival_session:
        try:
            survival_output = survival_session.run(None, {survival_input: input_data})
            survival_raw = float(survival_output[0][0][0])
        except Exception as e:
            print(f"[ERROR] Survival model inference error: {e}")
            survival_raw = 0.0
    else:
        survival_raw = 400.0

    result = {
        "env_status": [env_label],
        "survival_prediction": [[float(survival_raw)]],
    }

    try:
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT_PATH.open("w", encoding="utf-8") as f:
            json.dump(result, f, indent=4)
        print(f"[OK] Result saved to {OUTPUT_PATH}")
    except Exception as e:
        print(f"[WARN] Could not save results: {e}")

    return result
