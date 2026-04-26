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
python main.py
```

Keys while webcam window is running:

- `A` -> Air-Writing mode ON
- `G` -> Gesture control mode ON
- `ESC` -> Exit

`python gesture_detection.py` is still supported as a backward-compatible launcher.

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

### Train Air-Writing CNN Model

```bash
cd ai-module
python train_airwrite_model.py --output models/airwrite_model.h5 --epochs 4
```

If `models/airwrite_model.h5` does not exist, it is also auto-trained on first Air-Writing recognition attempt.

## Air-Writing Recognition Mode

This project now includes a full Air-Writing mode on top of gesture control.

- **Mode switch**
  - Gesture mode: default
  - Air-Writing mode: press `A`
  - Back to gesture mode: press `G`
- **Drawing**
  - Use **index finger gesture** (single-finger point) to draw trajectory
  - Drawing uses fingertip landmark **ID 8**
  - Trajectory is smoothed with a moving-average filter
- **Recognition trigger**
  - Make a **fist** to finalize drawing and run recognition
  - Recognized character is printed in terminal and auto-typed via `pyautogui.write()`
- **Canvas clear**
  - Hold **open palm** for ~1 second to clear the Air-Writing canvas

### New AI Module Files

- `ai-module/main.py` - unified entry point with mode switching
- `ai-module/hand_tracking.py` - MediaPipe hand tracking wrapper
- `ai-module/gesture_controller.py` - existing gesture-control pipeline extraction
- `ai-module/airwrite_mode.py` - Air-Writing interaction/state logic
- `ai-module/airwrite_recognizer.py` - preprocessing + inference pipeline
- `ai-module/airwrite_model.py` - CNN training/loading/prediction
- `ai-module/train_airwrite_model.py` - explicit model training script
- `ai-module/test_airwrite_model.py` - quick prediction test script

### Air-Writing Quick Test

```bash
cd ai-module
python test_airwrite_model.py --char 8 --model models/airwrite_model.h5
```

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
