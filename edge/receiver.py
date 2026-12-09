import re
import time

import adafruit_rfm9x
import board
import busio
import digitalio

from inference import run_inference

# LoRa SPI setup (Raspberry Pi 5)
spi = busio.SPI(board.SCK, MOSI=board.MOSI, MISO=board.MISO)
CS = digitalio.DigitalInOut(board.D5)
RESET = digitalio.DigitalInOut(board.D25)
rfm9x = adafruit_rfm9x.RFM9x(spi, CS, RESET, 433.0)


def parse_lora_data(data: str):
    """
    Extract MQ2, MQ7, and MQ135 values from the received LoRa payload.

    Supports formats such as:
        'MQ2:123 MQ7:456 MQ135:789'
        'Received: 382, MQ7:1091, MQ135:233'
    """
    matches = re.findall(r"(MQ2|MQ7|MQ135)\s*[:=]\s*(\d+)", data, re.IGNORECASE)
    if not matches:
        return None

    sensor_data = {sensor.upper(): float(value) for sensor, value in matches}
    for sensor in ("MQ2", "MQ7", "MQ135"):
        sensor_data.setdefault(sensor, 0.0)

    return sensor_data


def main():
    print("[INFO] Starting LoRa Receiver... Waiting for packets...\n")

    while True:
        try:
            packet = rfm9x.receive(timeout=2.0)
            if packet:
                raw = packet.decode("utf-8", errors="ignore").strip()
                print(f"\n[RX] Received packet: {raw}")

                data = parse_lora_data(raw)
                if data:
                    try:
                        result = run_inference(data["MQ2"], data["MQ7"], data["MQ135"])
                        env_status = result.get("env_status", ["Unknown"])[0]
                        survival_prediction = result.get("survival_prediction", [[0]])[0][0]

                        print("\nSensor Readings:")
                        print(f"  MQ2   = {data['MQ2']}")
                        print(f"  MQ7   = {data['MQ7']}")
                        print(f"  MQ135 = {data['MQ135']}")

                        print("\nAI Inference Result:")
                        print(f"  Environment Status : {env_status}")
                        print(f"  Survival Prediction: {survival_prediction:.2f} seconds")
                        print("-" * 55)
                    except Exception as e:
                        print(f"[ERROR] Inference failed: {e}")
                else:
                    print("[WARN] Invalid packet format, skipping.")
            else:
                print("[INFO] Waiting for packets...")

            time.sleep(0.5)
        except KeyboardInterrupt:
            print("\n[INFO] Receiver stopped by user.")
            break
        except Exception as e:
            print(f"[ERROR] Receiver loop error: {e}")
            time.sleep(1)


if __name__ == "__main__":
    main()
