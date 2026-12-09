# Hardware & Raspberry Pi 5 Setup Guide

This guide covers the hardware wiring, system dependencies, and scikit-learn to ONNX conversion workflow for the Naakshatra LoRa receiver node on Raspberry Pi 5.

## Wiring & Pin Configuration

### LoRa RFM9x Module to Raspberry Pi 5

| LoRa Pin | Raspberry Pi Pin | GPIO | Description |
| --- | --- | --- | --- |
| VCC | 3.3V | — | Power |
| GND | GND | — | Ground |
| SCK | Pin 23 | GPIO 11 | SPI Clock |
| MOSI | Pin 19 | GPIO 10 | SPI MOSI |
| MISO | Pin 21 | GPIO 9 | SPI MISO |
| NSS (CS) | Pin 29 | GPIO 5 | Chip Select |
| RESET | Pin 22 | GPIO 25 | Reset |
| DIO0 (IRQ) | Pin 18 | GPIO 24 | Interrupt |

### Transmitter Node (ESP32 / Arduino)

See [`firmware/lora-transmitter/lora-transmitter.ino`](../firmware/lora-transmitter/lora-transmitter.ino):

- **MQ-2** (Combustible Gas / Smoke): GPIO `34`
- **MQ-7** (Carbon Monoxide): GPIO `35`
- **MQ-135** (Air Quality): GPIO `32`
- **LoRa SPI**: SCK `18`, MISO `19`, MOSI `23`, SS `5`, RST `14`, DIO0 `2` (`433 MHz`)

### Reference Pinout Photos

![Pin Configuration 1](./images/pin_configuration_1.jpg)

![Pin Configuration 2](./images/pin_configuration_2.jpg)

## Raspberry Pi 5 Software Prerequisites

- Raspberry Pi OS (Bookworm or newer)
- Python 3.11+ (virtual environment recommended)
- SPI enabled via `raspi-config`

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-dev python3-lgpio swig gpiod
pip install --upgrade pip
pip install -r ../edge/requirements.txt
```

## Exporting Scikit-Learn Models to ONNX

If retraining the Random Forest models, export them with `skl2onnx` using a 3-feature float input tensor (`[MQ2, MQ7, MQ135]`):

```python
import joblib
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

rf_model = joblib.load("env_status_model.pkl")
initial_type = [("float_input", FloatTensorType([None, 3]))]
onnx_model = convert_sklearn(rf_model, initial_types=initial_type)

with open("env_status_model.onnx", "wb") as f:
    f.write(onnx_model.SerializeToString())
```

Repeat the same process for `survival_timer_model.pkl` and place both `.onnx` files inside `edge/models/`.
