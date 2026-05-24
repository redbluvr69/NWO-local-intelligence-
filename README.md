# 🧠 Local Cognitive Architecture

**Enterprise-Grade Semantic Intelligence Platform — Self-Hosted, Private, and Fully Functional**

> *"A local, self-hosted cognitive architecture designed to emulate the capabilities of advanced enterprise decision platforms."*

---

## 🎯 What This Is

This is a **fully functional** local intelligence platform that replicates enterprise-grade semantic analysis systems (like Palantir Foundry) using:

- **GraphRAG** (Graph + Retrieval Augmented Generation) with ontology-driven entity extraction
- **Multi-Agent Orchestration** via LangGraph with cyclic self-correction loops
- **Hybrid Retrieval** combining vector similarity + graph traversal
- **Deep Web Research** for autonomous data collection
- **Local LLM Inference** — all data stays on your machine

### Key Capabilities

| Capability | Description |
|------------|-------------|
| 🔍 **Deep Analysis** | Multi-hop reasoning across thousands of documents |
| 🎯 **Loophole Detection** | Automated vulnerability and structural weakness identification |
| 📊 **Pattern Recognition** | Historical trend tracing and predictive indicators |
| ⚖️ **Entity Comparison** | Competitive intelligence with graph-backed evidence |
| 🌐 **Web Research** | Autonomous research and document collection |
| 🔄 **Self-Correction** | LangGraph agents critique and refine their own analysis |
| 🏗️ **Ontology-Driven** | Schema-constrained extraction reduces hallucination |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                            │
│         (CLI + Streamlit Dashboard)                           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              LANGGRAPH AGENT ORCHESTRATOR                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │Retriever │→ │ Drafter  │→ │  Critic  │→ │Synthesis │    │
│  └──────────┘  └──────────┘  └────┬─────┘  └──────────┘     │
│         ↑                         │                          │
│         └─────────────────────────┘ (loop until sufficient)   │
│  ┌──────────────┐  ┌──────────────┐                         │
│  │Loophole Hunter│  │Pattern Analyst│ (parallel specialists) │
│  └──────────────┘  └──────────────┘                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              HYBRID RETRIEVAL ENGINE                        │
│  ┌─────────────────────┐  ┌─────────────────────┐            │
│  │   VECTOR STORE      │  │   GRAPH STORE       │            │
│  │   (Qdrant)          │  │   (FalkorDB)        │            │
│  │   Semantic Search   │  │   Entity Relations  │            │
│  │   Document Chunks   │  │   Ontology Schema   │            │
│  └─────────────────────┘  └─────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              INGESTION PIPELINE                              │
│  Documents → Chunks → Entities → Relations → Graph + Vectors  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              LOCAL LLM (Ollama / vLLM)                       │
│  • Entity Extraction    • Relation Extraction               │
│  • Deep Analysis        • Critique & Refinement            │
│  • Report Synthesis       • Web Research Queries              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose**
- **Python 3.11+**
- **Ollama** (for local LLM) OR **vLLM** (for high-performance multi-GPU)
- **8GB+ RAM** (16GB+ recommended)
- **GPU optional** but recommended for larger models

### One-Command Setup

```bash
# 1. Clone/navigate to project
cd local_cognitive_architecture

# 2. Run setup script
./setup.sh
```

This will:
1. ✅ Check prerequisites
2. ✅ Start FalkorDB + Qdrant via Docker
3. ✅ Create Python virtual environment
4. ✅ Install all dependencies
5. ✅ Pull LLM model (if using Ollama)
6. ✅ Ingest sample intelligence documents

### Manual Setup (if preferred)

```bash
# 1. Start infrastructure
docker-compose up -d

# 2. Setup Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Configure LLM backend
# Option A: Ollama (easiest)
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.1:8b

# Option B: vLLM (high performance)
# pip install vllm
# python -m vllm.entrypoints.openai.api_server #   --model deepseek-ai/DeepSeek-V4-Pro #   --tensor-parallel-size 2

# 4. Ingest sample data
python main.py ingest source_documents/
```

---

## 📖 Usage

### Command Line Interface

```bash
source venv/bin/activate

# Query the knowledge base
python main.py query "Find vulnerabilities in Competitor Alpha"

# Deep intelligence analysis (with agent orchestration)
python main.py analyze "Analyze blockchain security loopholes and compare with historical breaches" --iterations 5

# Web research + auto-save
python main.py research "quantum computing threats to cryptography 2026"

# Compare two entities
python main.py compare "Bitcoin" "Ethereum"

# View system stats
python main.py stats
```

### Streamlit Dashboard

```bash
streamlit run dashboard.py
```

Then open **http://localhost:8501**

Features:
- 📥 Drag-and-drop document ingestion
- 🔍 Interactive query interface
- 🧠 Deep analysis with live agent progress
- 🌐 Web research with one-click save
- ⚖️ Entity comparison visualization
- 📊 Real-time system statistics

---

## 🏗️ Core Components

### 1. Ontology Schema (`scripts/ontology.py`)

Defines the semantic layer that constrains extraction:

- **11 Entity Types**: Competitor, Technology, Vulnerability, HistoricalTrend, Person, Organization, Document, Concept, Event, Product, Market
- **12 Relation Types**: DEPLOYS, EXPOSES, INFLUENCED_BY, COMPETES_WITH, DEPENDS_ON, CREATED_BY, PART_OF, LEADS_TO, MITIGATES, EXPLOITS, SIMILAR_TO, CONTRADICTS

### 2. Graph Store (`scripts/graph_store.py`)

FalkorDB wrapper with:
- Entity deduplication via SHA-256 hashing
- Neighborhood traversal (multi-hop reasoning)
- Community detection
- Cypher query execution

### 3. Vector Store (`scripts/vector_store.py`)

Qdrant wrapper with:
- Sentence-transformer embeddings (384-dim)
- Cosine similarity search
- Source-filtered retrieval
- Incremental updates

### 4. Ingestion Pipeline (`scripts/ingestion.py`)

End-to-end document processing:
- PDF, TXT, MD, DOCX, HTML support
- Sentence-aware chunking with overlap
- LLM-powered entity extraction (ontology-constrained)
- Relation extraction between entities
- Dual-write: Graph (entities/relations) + Vector (chunks)

### 5. Query Engine (`scripts/query_engine.py`)

Hybrid retrieval modes:
- `vector`: Semantic search only
- `graph`: Graph traversal only
- `hybrid`: Combined synthesis (default)
- `deep`: Multi-hop + full context analysis

Specialized queries:
- `find_loopholes()`: Vulnerability assessment
- `compare_entities()`: Competitive intelligence
- `trace_pattern()`: Historical analysis

### 6. Agent Orchestrator (`scripts/agent_orchestrator.py`)

LangGraph state machine with:
- **Retrieval Node**: Deep hybrid search
- **Drafter Node**: Comprehensive report generation
- **Critic Node**: Structured evaluation with confidence scoring
- **Loophole Hunter**: Specialized vulnerability analysis
- **Pattern Analyst**: Historical trend tracing
- **Synthesis Node**: Final report compilation

**Self-Correction Loop**: If critic finds gaps, the graph routes back to retriever for refinement (up to max_iterations).

### 7. Web Research (`scripts/web_research.py`)

Autonomous intelligence gathering:
- DuckDuckGo search
- Page fetching and text extraction
- LLM-generated search queries (multi-angle coverage)
- Research synthesis into structured briefs
- Auto-save to `source_documents/` for ingestion

---

## 🔧 Configuration

Edit `.env` to customize:

```env
# LLM Backend
LLM_API_BASE=http://localhost:11434/v1   # Ollama
LLM_MODEL=llama3.1:8b

# Or for vLLM:
# LLM_API_BASE=http://localhost:8000/v1
# LLM_MODEL=deepseek-ai/DeepSeek-V4-Pro

# Databases
FALKOR_HOST=localhost
FALKOR_PORT=6379
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Agent Behavior
MAX_ITERATIONS=5
CONFIDENCE_THRESHOLD=0.85

# Ingestion
CHUNK_SIZE=512
CHUNK_OVERLAP=128
```

---

## 🧪 Example Workflow

### Scenario: Competitive Intelligence on Blockchain Security

```bash
# Step 1: Research web for latest threats
python main.py research "blockchain validator vulnerabilities 2026"

# Step 2: Ingest the research + your internal documents
python main.py ingest source_documents/

# Step 3: Run deep analysis
python main.py analyze "Find all structural loopholes in Competitor Alpha's validator architecture, compare against SecureChain and TrustLedger, trace historical breach patterns, and predict likely attack vectors" --iterations 5

# Step 4: Compare specific entities
python main.py compare "Competitor Alpha" "SecureChain Inc"

# Step 5: Check system stats
python main.py stats
```

**Expected Output**: A comprehensive intelligence report with:
- Executive summary
- Key findings with cited evidence
- Rated loopholes (Critical/High/Medium/Low)
- Historical pattern predictions
- Strategic recommendations
- Confidence assessment

---

## 💻 Hardware Recommendations

| Setup | Hardware | LLM Backend | Performance |
|-------|----------|-------------|-------------|
| **Minimal** | 8GB RAM, CPU only | Ollama + llama3.1:8b | ~5-10 tok/s |
| **Standard** | 16GB RAM, RTX 3060 | Ollama + llama3.1:70b (Q4) | ~15-20 tok/s |
| **Professional** | 32GB RAM, RTX 4090 | vLLM + 70B model | ~30-50 tok/s |
| **Enterprise** | 128GB RAM, 2x H100 | vLLM + DeepSeek-V4-Pro | ~100+ tok/s |

---

## 🔒 Security & Privacy

- **All data stays local**: No API calls to OpenAI, Anthropic, etc.
- **Private knowledge graphs**: Your data never leaves your machine
- **Permission-aware**: Document-level access controls (future)
- **Air-gappable**: Works fully offline after initial setup

---

## 📂 Project Structure

```
local_cognitive_architecture/
├── docker-compose.yml          # Infrastructure (FalkorDB + Qdrant)
├── requirements.txt            # Python dependencies
├── .env                        # Configuration
├── setup.sh                    # One-command setup
├── main.py                     # CLI entry point
├── dashboard.py                # Streamlit web UI
│
├── scripts/
│   ├── config.py               # Centralized configuration
│   ├── ontology.py             # Semantic schema definitions
│   ├── graph_store.py          # FalkorDB wrapper
│   ├── vector_store.py         # Qdrant wrapper
│   ├── llm_client.py           # OpenAI-compatible LLM client
│   ├── doc_processor.py        # Document parsing & chunking
│   ├── ingestion.py            # Ingestion pipeline orchestrator
│   ├── query_engine.py         # Hybrid retrieval engine
│   ├── agent_orchestrator.py   # LangGraph state machine
│   └── web_research.py         # Web research tool
│
├── source_documents/           # Your intelligence documents
│   ├── competitor_alpha_intelligence.txt
│   └── blockchain_security_history.txt
│
└── reports/                      # Generated analysis reports
```

---

## 🛠️ Advanced Usage

### Custom Ontology

Edit `scripts/ontology.py` to define domain-specific entities:

```python
# Add custom entity type
EntityType.MALWARE = "Malware"

# Add custom relation
RelationType.INFECTS = "INFECTS"
```

### Custom Agent Workflows

Modify `scripts/agent_orchestrator.py` to add specialized agents:

```python
builder.add_node("financial_analyst", nodes.financial_node)
builder.add_edge("critic", "financial_analyst")
```

### Batch Ingestion

```python
from scripts.ingestion import IngestionPipeline

pipeline = IngestionPipeline()
results = pipeline.ingest_directory("./my_documents/")
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `Connection refused` to FalkorDB | `docker-compose up -d` |
| `Module not found` | `source venv/bin/activate` |
| Ollama model not found | `ollama pull llama3.1:8b` |
| Slow inference | Use smaller model or enable GPU |
| Out of memory | Reduce `CHUNK_SIZE` or use Q4 quantization |
| Docker port conflict | Edit `docker-compose.yml` ports |

---

## 📚 Theory & Design

This implementation follows the architecture described in:

- **GraphRAG**: Microsoft Research's graph-based RAG methodology
- **LangGraph**: Cyclic agent workflows with persistent state
- **Ontology-Driven Extraction**: Schema-constrained NLP to reduce hallucination
- **Hybrid Retrieval**: Vector similarity + graph traversal for multi-hop reasoning

The system transforms flat document retrieval into **operational decision intelligence** by:
1. Projecting unstructured text onto a formal ontology
2. Maintaining persistent entity relationships in a graph
3. Enabling multi-hop reasoning across connected concepts
4. Using cyclic agent workflows for self-correcting analysis

---

## 🤝 Contributing

This is a functional prototype. To extend:

1. Add more entity/relation types to `ontology.py`
2. Implement custom agent nodes in `agent_orchestrator.py`
3. Add new document parsers to `doc_processor.py`
4. Integrate additional LLM backends in `llm_client.py`

---

## 📜 License

MIT License — Use freely for research, commercial, or personal intelligence analysis.

---

**Built for analysts who need Palantir-grade intelligence without the cloud dependency.**
