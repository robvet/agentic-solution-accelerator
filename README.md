# Agentic Accelerator - Project Template

A reusable project template and reference architecture for building deterministic agentic AI applications.

This accelerator provides the infrastructure, patterns, and placeholder reference implementations needed to quickly stand up a single-agent system with structured I/O, confidence-based routing, and grounded tool execution.

## What's Included

### Infrastructure (ready to use)
- **Orchestrator** — Intent classification, confidence-based routing (execute / clarify / fallback), tool dispatch
- **ToolRegistry** — Discovery-based tool registration with dynamic capabilities
- **Memory System** — Sliding window + progressive summarization via `IMemoryStore` protocol
- **LLM Service** — Azure OpenAI integration with Pydantic structured output
- **Observability** — OpenTelemetry tracing to Application Insights
- **API** — FastAPI backend with health check and chat endpoints
- **UI** — Streamlit two-panel dashboard (Agent Dashboard + Customer View)
- **Evaluations** — Test data generation + GPT-as-judge scoring + Azure AI Foundry upload

### Placeholder Tools (reference implementations)
Three tools demonstrate the universal patterns — replace with your domain:

| Tool | Pattern | Example |
|------|---------|---------|
| **KnowledgeBaseTool** | LLM + grounding data → structured facts | FAQ, policy lookup |
| **RecordLookupTool** | Entity-driven data lookup → status | Order tracking, case lookup |
| **ActionTool** | Mutation + confirmation → result | Cancel, escalate, update |

## How to Use

### 1) Create the Environment

In **VS Code**, open the Terminal and run:

```powershell
.\setup-environment.ps1
```

> Creates a Python virtual environment and installs all dependencies from `requirements.txt`.

### 2) Add Azure Services

1. Copy `.env.example` to `.env`
2. In **Azure AI Foundry**, deploy:
   - A **foundational model** (e.g., `gpt-5.2`) for inference
   - A **smaller model** (e.g., `gpt-4.1-mini`) for classification and summarization
3. Deploy **Application Insights** for telemetry
4. Add connection details to `.env`

### 3) Run the Application

```powershell
# Start the API backend (port 8000)
cd src
python run.py

# In a second terminal, start the UI (port 8501)
cd src/ui
streamlit run streamlit_app.py
```

## Customizing for Your Domain

1. **Replace data files** in `src/data/` with your domain data
2. **Replace tool implementations** in `src/app/tools/` — follow the existing patterns
3. **Update prompts** in `src/app/prompts/` for your domain context
4. **Update models** in `src/app/models/` for your request/response shapes
5. **Update intents** in `src/app/models/classification/response.py` — add your `SUPPORTED_INTENTS`
6. **Register tools** in `src/main.py` and `src/app/api/routes.py`



