# Naakshatra — LoRa Environmental Telemetry & Survival Prediction System

Naakshatra solves the challenge of monitoring hazardous environments and assessing human survival windows in real time when conventional Wi-Fi or cellular networks are unavailable or degraded—such as in disaster zones, underground sites, or remote field operations. Using low-power gas sensors (MQ-2, MQ-7, MQ-135) over 433 MHz LoRa and on-device ONNX inference on a Raspberry Pi 5, it classifies air-quality risk (`Safe`, `Caution`, `Danger`), estimates remaining survival time in seconds, and streams live alerts and mission telemetry to responders via a WebSocket-backed dashboard.

## Architecture

```text
[MQ-2 / MQ-7 / MQ-135 Sensors]
        │  (Analog readings)
        ▼
[ESP32 LoRa Transmitter]  ── 433 MHz LoRa ──▶  [Raspberry Pi 5 Receiver + ONNX Models]
  (firmware/lora-transmitter)                     (edge/receiver.py + edge/inference.py)
                                                            │
                                                            ▼  (predictions.json)
[Next.js Web Dashboard]  ◀── REST + Socket.IO ──  [Node.js / Express Backend + MongoDB]
  (frontend/)                                       (backend/src/)
```

## Repository Structure

```text
.
├── README.md
├── .gitignore
├── docs/
│   ├── hardware-setup.md              # Raspberry Pi 5, LoRa wiring, and ONNX export guide
│   └── images/
│       ├── pin_configuration_1.jpg
│       └── pin_configuration_2.jpg
├── firmware/
│   └── lora-transmitter/
│       └── lora-transmitter.ino       # ESP32 / Arduino MQ sensor + 433 MHz LoRa sketch
├── edge/
│   ├── README.md                      # Edge receiver & ONNX inference instructions
│   ├── requirements.txt               # Python dependencies
│   ├── inference.py                   # ONNX runtime inference (env status + survival timer)
│   ├── receiver.py                    # RFM9x LoRa receiver feeding inference.py
│   ├── lora_onnx_pipeline.py          # Standalone LoRa-to-JSONL inference pipeline
│   └── models/
│       ├── env_status_model.onnx      # Environment classification model (Safe/Caution/Danger)
│       └── survival_timer_model.onnx  # Survival time regression model (seconds)
├── backend/
│   ├── .env.example
│   ├── package.json
│   └── src/
│       ├── server.js                  # Express + Socket.IO entry point
│       ├── config/db.js               # MongoDB connection setup
│       ├── controllers/               # Auth, environment, heatmap, mission, survival handlers
│       ├── data/                      # Live predictions.json and sample-output.json
│       ├── middleware/authMiddleware.js
│       ├── models/                    # Mongoose schemas (User, Node, Mission)
│       ├── routes/                    # Express route definitions
│       ├── socket/socketHandler.js    # Mission room WebSocket events
│       └── utils/                     # Predictions loader & file watcher
└── frontend/
    ├── .env.example
    ├── next.config.js
    ├── package.json
    └── src/
        ├── app/node/page.tsx          # Real-time node telemetry page
        └── lib/api/                   # Axios API client
```

## Getting Started

### 1. Firmware (LoRa Sensor Node)

Open `firmware/lora-transmitter/lora-transmitter.ino` in the Arduino IDE (or PlatformIO), install the `LoRa` library, verify the pin definitions, and flash to your ESP32 board. See [docs/hardware-setup.md](docs/hardware-setup.md) for wiring diagrams and pin mappings.

### 2. Edge Receiver & ONNX Inference (Raspberry Pi 5)

```bash
cd edge
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 receiver.py
```

By default, `edge/inference.py` writes predictions to `backend/src/data/predictions.json`. See [edge/README.md](edge/README.md) for environment variable overrides.

### 3. Backend API & Socket.IO Server

```bash
cd backend
cp .env.example .env
npm install
npm run dev
```

The server listens on `PORT` (default `4000`) and exposes:

- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`
- **Missions**: `POST /api/missions`, `GET /api/missions`, `GET /api/:id`
- **Telemetry**: `GET /api/heatmap`, `GET /api/gaslevel`, `GET /api/loc`, `GET /api/envstatus`, `GET /api/survivalt`
- **Socket.IO events**: `heatmap-data`, `env_update`, `survival_update`, `create_mission_room`, `join_mission`, `mission_update`

### 4. Frontend Dashboard

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

## Documentation

- [Hardware & Raspberry Pi 5 Setup Guide](docs/hardware-setup.md)
- [Edge Receiver & ONNX Inference Guide](edge/README.md)
