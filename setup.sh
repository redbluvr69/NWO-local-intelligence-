#!/bin/bash
# Local Cognitive Architecture - Setup Script
# One-command setup for the intelligence platform

set -e

echo "=================================="
echo "🧠 Local Cognitive Architecture"
echo "   Setup Script"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check prerequisites
echo "[1/6] Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker not found. Please install Docker first.${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ docker-compose not found. Please install docker-compose.${NC}"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 not found. Please install Python 3.11+.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ All prerequisites met${NC}"

# Start Docker infrastructure
echo ""
echo "[2/6] Starting Docker infrastructure (FalkorDB + Qdrant)..."
docker-compose up -d

# Wait for services
echo ""
echo "[3/6] Waiting for services to be ready..."
sleep 5

# Check FalkorDB
for i in {1..30}; do
    if docker exec local_falkordb redis-cli -a localpass ping 2>/dev/null | grep -q "PONG"; then
        echo -e "${GREEN}✓ FalkorDB is ready${NC}"
        break
    fi
    echo "  Waiting for FalkorDB... ($i/30)"
    sleep 2
done

# Check Qdrant
for i in {1..30}; do
    if curl -s http://localhost:6333/healthz 2>/dev/null | grep -q "ok"; then
        echo -e "${GREEN}✓ Qdrant is ready${NC}"
        break
    fi
    echo "  Waiting for Qdrant... ($i/30)"
    sleep 2
done

# Setup Python environment
echo ""
echo "[4/6] Setting up Python environment..."

# Check if venv exists
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Created virtual environment${NC}"
fi

source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
echo ""
echo "[5/6] Installing Python dependencies..."
pip install -r requirements.txt

echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Check for Ollama
echo ""
echo "[6/6] Checking LLM backend..."

if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓ Ollama found${NC}"

    # Check if model is available
    if ! ollama list | grep -q "llama3.1"; then
        echo -e "${YELLOW}⚠️  llama3.1:8b not found. Pulling...${NC}"
        ollama pull llama3.1:8b
    else
        echo -e "${GREEN}✓ llama3.1:8b is available${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Ollama not found. Please install Ollama for local LLM inference:${NC}"
    echo "   curl -fsSL https://ollama.com/install.sh | sh"
    echo ""
    echo -e "${YELLOW}   Or configure .env to use vLLM or another OpenAI-compatible endpoint.${NC}"
fi

# Ingest sample data
echo ""
echo "[Bonus] Ingesting sample intelligence documents..."
source venv/bin/activate
python3 main.py ingest source_documents/

echo ""
echo "=================================="
echo -e "${GREEN}🎉 Setup Complete!${NC}"
echo "=================================="
echo ""
echo "Quick Start Commands:"
echo "  source venv/bin/activate"
echo "  python3 main.py query 'Find vulnerabilities in Competitor Alpha'"
echo "  python3 main.py analyze 'Analyze blockchain security loopholes' --iterations 5"
echo "  python3 main.py research 'quantum computing threats'"
echo "  streamlit run dashboard.py"
echo ""
echo "Dashboard: http://localhost:8501"
echo "FalkorDB UI: http://localhost:3000"
echo "Qdrant UI: http://localhost:6333/dashboard"
echo ""
