# Smart City Traffic Optimization Platform 🚦🏙️

A scalable, production-ready, microservices-based platform designed to monitor, simulate, and optimize urban traffic flows in real-time.

---

## 🏗️ Architecture Overview

The system follows a **Modular Microservice Architecture** with a clear separation of concerns across AI vision processing, traffic simulation, dynamic route planning, adaptive traffic signal optimization, and core API management.

```
                                    +-----------------------+
                                    | React Frontend (Vite) |
                                    |  TailwindCSS + Leaflet|
                                    +-----------+-----------+
                                                |
                                                v (REST / WebSockets)
                                    +-----------+-----------+
                                    |      API Gateway      |
                                    |  (backend-api FastAPI)|
                                    +-----+-----+-----+-----+
                                          |     |     |
          +-------------------------------+     |     +-------------------------------+
          |                                     |                                     |
          v                                     v                                     v
+-------------------+                 +-------------------+                 +-------------------+
|    AI Service     |                 |Simulation Service |                 |  Routing Service  |
| (YOLOv8 Vision)   |                 |   (SUMO + TraCI)  |                 | (Graph/A* Route)  |
+---------+---------+                 +---------+---------+                 +---------+---------+
          |                                     |                                     |
          +-------------------------------+     |     +-------------------------------+
                                          \     v     /
                                     +----+-----------+----+
                                     |   Signal Service    |
                                     | (Adaptive Control)  |
                                     +----------+----------+
                                                |
                                    +-----------+-----------+
                                    | PostgreSQL (PostGIS)  |
                                    |       & Redis         |
                                    +-----------------------+
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, TailwindCSS, Leaflet | Real-time map rendering, signal dashboards, metrics visualization |
| **Main API / Gateway** | FastAPI, Python 3.11, Pydantic v2 | API routing, orchestration, auth, domain business logic |
| **AI Computer Vision** | YOLOv8 (Ultralytics), OpenCV | Vehicle detection, queue estimation, camera feed processing |
| **Traffic Simulation** | SUMO (Simulation of Urban MObility), TraCI | Microscopic traffic simulation, grid scenario execution |
| **Routing Engine** | NetworkX, SciPy | Congestion-aware dynamic route optimization |
| **Signal Controller** | Custom Actuated & RL Controllers | Real-time adaptive traffic light timing |
| **Database** | PostgreSQL + PostGIS | Geospatial road networks, telemetry, system logs |
| **Cache & Queue** | Redis | Low-latency caching, pub/sub for real-time telemetry streaming |
| **Containerization** | Docker, Docker Compose | Scalable, reproducible multi-service deployment |

---

## 📁 Repository Directory Structure

```text
smart-city-traffic/
├── .env.example                       # Centralized environment variable template
├── .gitignore                          # Global git ignore definitions
├── docker-compose.yml                  # Multi-container orchestration specification
├── README.md                           # System architecture & documentation
│
├── services/                           # Microservices Directory
│   ├── backend-api/                    # Core Backend & Gateway (Clean Architecture)
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── src/
│   │       ├── domain/                 # Business domain models & contracts (Framework-agnostic)
│   │       │   ├── entities/           # Core domain entities (Junction, Route, Vehicle)
│   │       │   └── interfaces/         # Repository & service contracts
│   │       ├── use_cases/              # Application business logic (Traffic analysis, Signal override)
│   │       │   ├── traffic/
│   │       │   ├── signals/
│   │       │   └── analytics/
│   │       ├── infrastructure/         # External integrations & data persistence
│   │       │   ├── database/           # PostgreSQL/PostGIS ORM & migrations
│   │       │   ├── cache/              # Redis caching adapters
│   │       │   ├── messaging/          # Redis Pub/Sub & event bus handlers
│   │       │   └── external/           # HTTP clients to microservices
│   │       ├── api/                    # Delivery / Presentation layer
│   │       │   ├── v1/                 # REST API endpoints & WebSocket handlers
│   │       │   ├── dependencies.py     # FastAPI dependency injection
│   │       │   └── main.py             # FastAPI entrypoint
│   │       └── config/                 # Service configuration & settings
│   │
│   ├── ai-service/                     # YOLOv8 Computer Vision Microservice
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── src/
│   │       ├── models/                 # YOLO weights & model execution wrappers
│   │       ├── pipeline/               # OpenCV frame grabber & RTSP stream processor
│   │       ├── detector/               # Vehicle detection, tracking & queue counter
│   │       ├── api/                    # Microservice HTTP/WebSocket endpoints
│   │       └── config/                 # Vision threshold & model settings
│   │
│   ├── simulation-service/             # SUMO + TraCI Traffic Simulation Engine
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── src/
│   │       ├── sumo/                   # SUMO XML network (.net.xml) & route (.rou.xml) files
│   │       ├── traci_client/           # TraCI socket connection & simulation stepping client
│   │       ├── scenarios/              # Grid topology & congestion stress test scenarios
│   │       ├── api/                    # Simulation playback & trigger controls
│   │       └── config/                 # SUMO home & execution config
│   │
│   ├── routing-service/                # Dynamic Route Optimization Service
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── src/
│   │       ├── algorithms/             # A*, Dijkstra, & dynamic cost functions
│   │       ├── graph/                  # Road network graph builder (NetworkX)
│   │       ├── api/                    # Route calculation endpoints
│   │       └── config/
│   │
│   └── signal-service/                 # Adaptive Traffic Light Control Service
│       ├── Dockerfile
│       ├── requirements.txt
│       └── src/
│           ├── control/                # Signal state machine & phase controllers
│           ├── algorithms/             # Fixed, actuated, Green Wave & RL controllers
│           ├── api/                    # Signal state & override endpoints
│           └── config/
│
├── frontend/                           # React + TypeScript + Vite Web Application
│   ├── Dockerfile                      # Multi-stage Nginx container build
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
│       ├── assets/                     # Icons, static images, map markers
│       ├── components/                 # Reusable UI primitives (Atomic Design)
│       │   ├── common/                 # Buttons, Modals, Badges, Loaders
│       │   ├── layout/                 # Sidebar, Header, Page wrapper
│       │   └── ui/                     # Glassmorphism panels, metric cards
│       ├── features/                   # Domain Feature Modules
│       │   ├── map/                    # Leaflet interactive map, traffic heatmap & layers
│       │   ├── signals/                # Traffic signal controllers & state monitors
│       │   ├── simulation/             # SUMO control panel (play, pause, speed, inject)
│       │   ├── analytics/              # Real-time traffic charts (Recharts)
│       │   └── camera-feeds/           # YOLO vision stream overlays & vehicle count HUD
│       ├── hooks/                      # Custom hooks (useWebSocket, useMapBounds, etc.)
│       ├── services/                   # Axios API clients & WebSocket managers
│       ├── store/                      # Global state management (Zustand)
│       ├── types/                      # TypeScript definitions & API contract interfaces
│       ├── utils/                      # GeoJSON parsing, coordinate utilities
│       └── pages/                      # Page components (Dashboard, Analytics, Admin)
│
└── shared/                             # Shared Contracts & Definitions
    ├── schemas/                        # Common Pydantic / JSON schema definitions
    └── proto/                          # Protobuf definitions for inter-service gRPC (optional)
```

---

## 🔍 Detailed Folder & Module Explanations

### 1. `services/backend-api/` (FastAPI Core & API Gateway)
Follows **Clean Architecture** (Dependency Rule: inner layers know nothing about outer layers):
* **`domain/`**: The heart of the system. Contains domain entities (e.g. `Junction`, `Route`, `VehicleTelemetry`) and interface definitions (`ITrafficRepository`, `ISignalClient`). Contains ZERO framework imports.
* **`use_cases/`**: Encapsulates specific application features, such as processing real-time telemetry, overriding signal timings during emergencies, and generating traffic bottleneck alerts.
* **`infrastructure/`**: Implements technical details—PostgreSQL PostGIS queries via SQLAlchemy/AsyncPG, Redis caching layer, and HTTP clients to communicate with sub-services.
* **`api/`**: The FastAPI delivery layer. Translates HTTP requests / WebSockets into use-case executions.

### 2. `services/ai-service/` (YOLOv8 Vision Processing)
* **`models/`**: Manages model initialization, downloading weights, and running GPU/CPU hardware acceleration (ONNX / TensorRT / PyTorch).
* **`pipeline/`**: Handles multi-camera RTSP/HTTP video stream ingestion and frame decoding using OpenCV.
* **`detector/`**: Performs vehicle detection (cars, buses, trucks, motorcycles), bounding box tracking (ByteTrack/SORT), and real-time lane density counting.
* **`api/`**: Exposes vehicle count telemetry endpoints and WebSocket feeds to the main backend.

### 3. `services/simulation-service/` (SUMO + TraCI Integration)
* **`sumo/`**: Stores SUMO network geometries (`.net.xml`), induction loops, and vehicle route definitions (`.rou.xml`).
* **`traci_client/`**: Manages the socket interface to SUMO (`traci`), providing fine-grained control over simulation step execution, vehicle insertion, and lane speed modifications.
* **`scenarios/`**: Configurable scenario generators (e.g., peak-hour rush, traffic accidents, emergency vehicle priority routing).
* **`api/`**: Exposes simulation control APIs (start, pause, step, reset, set speed multiplier).

### 4. `services/routing-service/` (Dynamic Congestion-Aware Routing)
* **`graph/`**: Builds and updates an in-memory road network graph (NetworkX) using road node coordinates and segment distances.
* **`algorithms/`**: Dynamically adjusts graph edge weights based on live speed and density updates from the AI and simulation services, computing optimal paths via $A^*$ or Dijkstra.
* **`api/`**: Provides route planning endpoints for civilian traffic, navigation apps, and emergency response units.

### 5. `services/signal-service/` (Adaptive Traffic Light Controller)
* **`control/`**: Encapsulates traffic light state machines (Red, Yellow, Green phases, minimum green times, phase transition safety buffers).
* **`algorithms/`**: Contains adaptive algorithms including Webster's delay model, green-wave coordination, and Reinforcement Learning (RL) agents for intelligent phase duration adjustment.
* **`api/`**: Receives vehicle density triggers and responds with optimal green light allocation.

### 6. `frontend/` (React + TypeScript + Vite + TailwindCSS + Leaflet)
Follows **Component-Based & Feature-Driven Architecture**:
* **`components/`**: Atomic, reusable UI primitives (Buttons, Cards, Modals, Badges) decoupled from domain logic.
* **`features/`**: Modular domain features grouping components, hooks, and services related to a single capability (Map, Simulation Controls, Signals, Analytics, Camera feeds).
* **`hooks/`**: Extracted React hooks for managing WebSocket state, Leaflet layer subscriptions, and responsive map bounds.
* **`store/`**: Centralized state management using Zustand for fast, predictable updates across complex map overlays and chart widgets.
* **`services/`**: API abstraction layer isolating HTTP requests and WebSocket connections from UI logic.

### 7. `shared/`
* Stores shared Pydantic data schemas, DTOs, and protocol specifications used across python services to prevent duplication and drift in API contracts.

---

## 🚀 Docker Deployment Quickstart

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+

### Step-by-Step Launch
1. **Clone the repository & copy environment configuration:**
   ```bash
   cp .env.example .env
   ```

2. **Build and launch all services:**
   ```bash
   docker compose up --build -d
   ```

3. **Verify running containers:**
   ```bash
   docker compose ps
   ```

4. **Access Applications & Services:**
   - **Web Dashboard (Frontend):** `http://localhost:3000`
   - **Backend API Gateway Docs:** `http://localhost:8000/docs`
   - **AI Vision Service:** `http://localhost:8001/docs`
   - **Traffic Simulation Service:** `http://localhost:8002/docs`
   - **Routing Service:** `http://localhost:8003/docs`
   - **Signal Control Service:** `http://localhost:8004/docs`

---

## 📝 License
This project is licensed under the MIT License - see the `LICENSE` file for details.
