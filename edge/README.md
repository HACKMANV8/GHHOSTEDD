# Edge LoRa Receiver & ONNX Inference

This directory contains the Raspberry Pi 5 LoRa receiver scripts and exported ONNX models for real-time environment classification (`Safe`, `Caution`, `Danger`) and survival timer prediction.

## Files

- `inference.py` — Loads `env_status_model.onnx` and `survival_timer_model.onnx`, runs inference on `(MQ2, MQ7, MQ135)` sensor values, and writes the latest prediction to `backend/src/data/predictions.json` (configurable via `PREDICTIONS_PATH`).
- `receiver.py` — Listens for LoRa packets on `433.0 MHz` via `adafruit_rfm9x` and passes parsed sensor readings to `inference.py`.
- `lora_onnx_pipeline.py` — Standalone pipeline that logs timestamped JSON lines to `results.jsonl` (configurable via `RESULTS_LOG_PATH`).
- `models/` — Pre-trained ONNX models (`env_status_model.onnx`, `survival_timer_model.onnx`).

## Quick Start (Raspberry Pi 5)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 receiver.py
```

## Environment Variables (Optional)

| Variable | Description | Default |
| --- | --- | --- |
| `ENV_MODEL_PATH` | Path to environment status ONNX model | `edge/models/env_status_model.onnx` |
| `SURVIVAL_MODEL_PATH` | Path to survival timer ONNX model | `edge/models/survival_timer_model.onnx` |
| `PREDICTIONS_PATH` | Output JSON path read by the backend | `backend/src/data/predictions.json` |
| `RESULTS_LOG_PATH` | JSONL log path for `lora_onnx_pipeline.py` | `edge/results.jsonl` |
