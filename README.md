# OmniFlow Pay 💳⚡
**Autonomous AI Stablecoin Payment & Conversion Assistant**

Built with **Google ADK (Agent Development Kit)**, **Gemini 2.5 Flash**, **Vertex AI Memory Bank**, **A2UI Visual Components**, and **Google Cloud Agent Runtime**.

---

## 🌟 Overview

**OmniFlow Pay** is an autonomous AI agent designed to streamline cross-border USD-to-USDC conversions, manage Sepolia testnet USDC & ETH gas balances, generate real-time conversion quotes, and trigger instant stablecoin payment transactions.

### Key Features
- 💰 **USDC & Gas Management**: Check live USDC wallet balances and Sepolia ETH gas estimations.
- 🔀 **USD-to-USDC Conversion Engine**: Generate fee-adjusted conversion quotes for fiat-to-stablecoin transfers.
- 🧠 **Vertex AI Memory Bank Integration**: Cross-session long-term memory for user payment preferences and transaction defaults.
- 🎨 **Native A2UI Card Rendering**: Dynamic A2UI surface updates (`beginRendering` and `surfaceUpdate`) rendering interactive cards.
- 🚀 **FinTech Web Portal**: Full-featured FastAPI proxy + modern CSS dashboard interface connected over the A2A (Agent-to-Agent) streaming protocol.

---

## 🛠️ Requirements & System Prerequisites

Before running the project, ensure you have:

- **Python 3.11+**
- **uv** (Fast Python package manager):
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- **Google Cloud SDK (`gcloud`)**:
  Must be installed and authenticated to your GCP account:
  ```bash
  gcloud auth login
  gcloud auth application-default login
  ```
- **GCP Project**:
  A Google Cloud project with the **Vertex AI API** (`aiplatform.googleapis.com`) enabled and IAM role **Vertex AI User** (`roles/aiplatform.user`).

---

## ⚙️ Environment Variables Configuration

Create a `.env` file in the project root based on `.env.example`:

```bash
# GCP Project & Location Configuration
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-east1

# Optional: Vertex AI Memory Bank URI (for cross-session memory)
MEMORY_SERVICE_URI=agentengine://142924966738788352

# Required ONLY for running the Web Frontend connected to a deployed Agent Runtime instance:
AGENT_ENGINE_RESOURCE_NAME=projects/YOUR_PROJECT_ID/locations/us-east1/reasoningEngines/YOUR_ENGINE_ID
AGENT_DIRECTORY=app
PORT=8085
```

---

## 🚀 Quick Start & How to Run

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/martinf19/buildwithgemini-omniflow-pay.git
cd buildwithgemini-omniflow-pay

# Install all Python dependencies using uv
uv sync
```

### 2. Option A: Run Local Agent Playground (ADK Web)

Launch the interactive local ADK web interface:

```bash
uv run adk web --port 8080 --allow_origins "*"
# Open http://localhost:8080 in your browser
```

### 3. Option B: Run the FinTech Dashboard & AI Copilot Web UI

To run the custom Web Frontend proxy connected to a deployed Agent Runtime:

```bash
export AGENT_ENGINE_RESOURCE_NAME="projects/586923797852/locations/us-east1/reasoningEngines/6107215346249236480"
export AGENT_DIRECTORY="app"
export PORT=8085

uv run python frontend/main.py
# Open http://localhost:8085 in your browser
```

### 4. Option C: Deploy Agent to Google Cloud Agent Runtime

Deploy your own cloud instance to Vertex AI Agent Runtime:

```bash
uv tool install google-agents-cli
agents-cli deploy --service-name omniflow-pay
```

---

## 📂 Project Structure

```
simple-agent/
├── app/                        # Core Agent Logic
│   ├── agent.py                # Tools, Callbacks, Memory Bank & Gemini configuration
│   └── a2ui_utils.py           # A2UI card component helper functions
├── frontend/                   # FinTech Dashboard & A2A Proxy
│   ├── main.py                 # FastAPI A2A client proxy with Protobuf message handling
│   └── static/
│       └── index.html          # Modern FinTech Dashboard & AI Copilot UI
├── tests/                      # Unit and integration test suite
├── agents-cli-manifest.yaml    # Deployment manifest for Cloud Agent Runtime
└── pyproject.toml              # Dependencies managed by uv
```

---

## 📝 Available Commands Summary

| Command | Description |
| ------- | ----------- |
| `uv sync` | Install all dependencies cleanly |
| `uv run adk web` | Launch local ADK dev web server |
| `uv run python frontend/main.py` | Run production FinTech Portal UI |
| `agents-cli deploy` | Deploy agent to Vertex AI Agent Runtime |
| `uv run pytest tests/` | Run automated unit test suite |

---

## 📄 License
Created for the **Build with Gemini** Google AI Agent Workshop.
