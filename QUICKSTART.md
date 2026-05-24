# 🚀 Quick Start Guide

## 5-Minute Setup

```bash
# 1. Start the databases
docker-compose up -d

# 2. Setup Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Install Ollama (macOS/Linux)
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.1:8b

# 4. Validate installation
python validate.py

# 5. Ingest sample data
python main.py ingest source_documents/

# 6. Run your first analysis
python main.py analyze "Find structural loopholes in Competitor Alpha and predict likely attack vectors"
```

## Common Commands

| Command | Purpose |
|---------|---------|
| `python main.py ingest <path>` | Add documents to knowledge base |
| `python main.py query "<question>"` | Quick search |
| `python main.py analyze "<query>" --iterations 5` | Deep intelligence analysis |
| `python main.py research "<topic>"` | Web research + auto-save |
| `python main.py compare "A" "B"` | Entity comparison |
| `python main.py stats` | System statistics |
| `streamlit run dashboard.py` | Launch web UI |
| `python demo.py` | Run component demo |
| `python validate.py` | Validate installation |
| `python test_system.py` | Integration test |

## Architecture at a Glance

```
User Query
    │
    ▼
┌─────────────────┐
│  LangGraph      │  ← Cyclic agent workflow
│  Orchestrator   │    (Retrieve → Draft → Critique → Loop)
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌────────┐
│ Vector │ │ Graph  │  ← Hybrid retrieval
│ Store  │ │ Store  │
│Qdrant  │ │FalkorDB│
└────┬───┘ └───┬────┘
     │         │
     └────┬────┘
          ▼
    ┌─────────────┐
    │  Local LLM  │  ← Ollama / vLLM
    │  (Private)  │
    └─────────────┘
```

## Troubleshooting

**Port conflicts?** Edit `docker-compose.yml` to change ports.

**Ollama not responding?** Run `ollama serve` in a separate terminal.

**Out of memory?** Use smaller model: `ollama pull llama3.2:3b`

**Slow performance?** Enable GPU: `ollama run llama3.1:8b` (auto-detects GPU)
