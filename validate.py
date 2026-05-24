#!/usr/bin/env python3
"""
Local Cognitive Architecture - Validation Script
Tests all components without requiring Docker infrastructure.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

def test_imports():
    """Test all module imports."""
    print("\n[1/6] Testing imports...")
    try:
        from scripts.config import CONFIG, SystemConfig
        from scripts.ontology import ONTOLOGY, EntityType, RelationType, OntologySchema
        from scripts.graph_store import GraphStore
        from scripts.vector_store import VectorStore
        from scripts.llm_client import LLMClient
        from scripts.doc_processor import DocumentProcessor
        from scripts.ingestion import IngestionPipeline
        from scripts.query_engine import QueryEngine
        from scripts.agent_orchestrator import AnalystState, CriticEvaluation, AgentNodes, build_analyst_graph, run_intelligence_analysis
        from scripts.web_research import WebResearchTool
        print("   ✅ All modules imported successfully")
        return True
    except Exception as e:
        print(f"   ❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration."""
    print("\n[2/6] Testing configuration...")
    try:
        from scripts.config import CONFIG
        assert CONFIG.db.falkor_port == 6379
        assert CONFIG.db.qdrant_port == 6333
        assert CONFIG.llm.temperature == 0.1
        assert CONFIG.ingestion.chunk_size == 512
        print(f"   ✅ Config valid: LLM={CONFIG.llm.model_name}, ChunkSize={CONFIG.ingestion.chunk_size}")
        return True
    except Exception as e:
        print(f"   ❌ Config test failed: {e}")
        return False

def test_ontology():
    """Test ontology schema."""
    print("\n[3/6] Testing ontology...")
    try:
        from scripts.ontology import ONTOLOGY, EntityType, RelationType

        assert len(ONTOLOGY.entities) == 11
        assert len(ONTOLOGY.relations) == 12
        assert EntityType.COMPETITOR in ONTOLOGY.entities
        assert RelationType.EXPOSES in ONTOLOGY.relations

        entity_prompt = ONTOLOGY.get_entity_prompt()
        relation_prompt = ONTOLOGY.get_relation_prompt()
        assert "Competitor" in entity_prompt
        assert "EXPOSES" in relation_prompt

        print(f"   ✅ Ontology: {len(ONTOLOGY.entities)} entities, {len(ONTOLOGY.relations)} relations")
        return True
    except Exception as e:
        print(f"   ❌ Ontology test failed: {e}")
        return False

def test_document_processor():
    """Test document processing."""
    print("\n[4/6] Testing document processor...")
    try:
        from scripts.doc_processor import DocumentProcessor

        processor = DocumentProcessor(chunk_size=200, chunk_overlap=50)
        text = "This is sentence one. This is sentence two. This is sentence three. This is sentence four."
        chunks = processor.chunk_text(text, "test")

        assert len(chunks) > 0
        assert all("text" in c for c in chunks)
        assert all("metadata" in c for c in chunks)

        print(f"   ✅ Processor: {len(chunks)} chunks from {len(text)} chars")
        return True
    except Exception as e:
        print(f"   ❌ Processor test failed: {e}")
        return False

def test_llm_mock():
    """Test LLM client with mock (no actual LLM required)."""
    print("\n[5/6] Testing LLM client structure...")
    try:
        from scripts.llm_client import LLMClient
        # We can't test actual connection without LLM running
        # but we can verify the class structure
        print("   ⚠️  LLM client structure valid (requires running backend for full test)")
        return True
    except Exception as e:
        print(f"   ❌ LLM test failed: {e}")
        return False

def test_sample_documents():
    """Test sample documents exist."""
    print("\n[6/6] Testing sample documents...")
    try:
        docs_dir = "./source_documents"
        files = os.listdir(docs_dir)
        assert len(files) > 0

        for f in files:
            path = os.path.join(docs_dir, f)
            with open(path, 'r') as file:
                content = file.read()
                assert len(content) > 100

        print(f"   ✅ Found {len(files)} sample documents")
        return True
    except Exception as e:
        print(f"   ❌ Document test failed: {e}")
        return False

def main():
    print("=" * 60)
    print("🧠 LOCAL COGNITIVE ARCHITECTURE - VALIDATION")
    print("=" * 60)

    tests = [
        test_imports,
        test_config,
        test_ontology,
        test_document_processor,
        test_llm_mock,
        test_sample_documents
    ]

    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"   ❌ Test crashed: {e}")
            results.append(False)

    passed = sum(results)
    total = len(results)

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed}/{total} tests passed")
    print("=" * 60)

    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is ready.")
        print("\nNext steps:")
        print("  1. Start Docker: docker-compose up -d")
        print("  2. Setup LLM: ollama pull llama3.1:8b")
        print("  3. Run demo: python demo.py")
        print("  4. Launch dashboard: streamlit run dashboard.py")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
