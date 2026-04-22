# AI-Based Hand Gesture Controlled Smart System with Real-Time Analytics Dashboard

Production-style full-stack project that detects hand gestures through webcam input, maps gestures to system controls, streams events to a Node.js backend, stores them in MongoDB, and visualizes live analytics in a React dashboard.

## Project Overview

This system combines computer vision, machine learning, backend analytics APIs, and real-time frontend updates:

- AI module detects gestures with OpenCV + MediaPipe
- Rule-based and ML (RandomForest) recognition pipeline
- Backend stores gesture events and serves analytics
- Dashboard receives Socket.IO updates in real time
- Export analytics as CSV and train custom gesture classes

## Core Features

- Real-time webcam hand tracking
- Gesture mapping:
  - Open palm -> Pause
  - Two fingers -> Volume Up
  - Fist -> Volume Down
  - Thumb Up -> Brightness Up
  - Thumb Down -> Brightness Down
  - Index finger -> Cursor movement
  - Pinch -> Mouse click
- Gesture event logging (`timestamp`, `gesture`, `confidence`, `responseTime`)
- REST APIs: `POST /gesture`, `GET /analytics`, `GET /stats`
- Real-time event push with Socket.IO
- Dark-themed professional React dashboard
- Charts for frequency, accuracy, and response time trends

## Tech Stack

- **Frontend:** React, Vite, Recharts, Socket.IO Client
- **Backend:** Node.js, Express, Mongoose, Socket.IO
- **AI Module:** Python, OpenCV, MediaPipe, scikit-learn, PyAutoGUI
- **Database:** MongoDB
- **Testing:** Jest + Supertest, Vitest + Testing Library

## Project Structure

```text
root/
├── frontend/
├── backend/
├── ai-module/
├── database/
├── tests/
├── README.md
├── requirements.txt
├── package.json
```

## Installation

### Prerequisite for AI Module (Important)

Use **Python 3.10 or 3.11** for webcam gesture detection.
`mediapipe` on Python 3.13/3.14 does not expose the legacy `solutions` API used by this project.

### 1) Backend

```bash
cd backend
npm install
copy .env.example .env
npm start
```

Backend runs at `http://localhost:5000`.

### 2) Frontend

```bash
cd frontend
npm install
npm start
```

Frontend runs at `http://localhost:3000`.

### 3) AI Module

```bash
cd ai-module
pip install -r ../requirements.txt
python gesture_detection.py
```

Press `q` to quit webcam loop.

## One-Click Run in VS Code

You can run from VS Code without typing commands:

1. Open Command Palette (`Ctrl+Shift+P`)
2. Run `Tasks: Run Task`
3. Choose:
   - `Run Full System` (starts backend, frontend, AI in separate terminals), or
   - `Run Backend` / `Run Frontend` / `Run AI Webcam` individually

The tasks are preconfigured in `.vscode/tasks.json`.

## Offline Run (Effortless)

Do one-time setup while internet is available:

```bash
cd backend && npm install
cd ../frontend && npm install
cd ../ai-module && pip install -r ../requirements.txt
```

After that, offline run is:

```bash
scripts\start-all.bat
```

Or run individually:

```bash
scripts\start-backend.bat
scripts\start-frontend.bat
scripts\start-ai.bat
```

## Optional Setup

### Seed Database

```bash
cd backend
npm run seed
```

### Train Custom Model (Phase 2)

1. Collect labeled samples:

```bash
cd ai-module
python collect_dataset.py --label Pause --samples 150
python collect_dataset.py --label "Volume Up" --samples 150
```

2. Train and save model:

```bash
python train_model.py --dataset data/gesture_dataset.npz --output models/gesture_model.pkl
```

`gesture_detection.py` auto-loads the model if available.

## API Endpoints

- `POST /gesture`
- `GET /analytics`
- `GET /stats`
- `GET /analytics/export/csv`
- `GET /health`

## Screenshots (Placeholders)

- `docs/screenshots/dashboard.png`
- `docs/screenshots/live-feed.png`
- `docs/screenshots/analytics.png`

## Testing

```bash
cd backend && npm test
cd frontend && npm test
```

## Environment Variables

### Backend (`backend/.env`)

- `PORT`
- `MONGO_URI`
- `CORS_ORIGIN`

### AI Module (`ai-module/.env` or OS env)

- `BACKEND_API_URL`
- `MODEL_PATH`

## Future Improvements

- Multi-hand tracking and user profiles
- Authentication + role-based access for dashboard
- Kafka/Redis event pipeline for high-throughput deployments
- Model versioning, drift detection, and online retraining
- Native desktop agent for richer OS controls
