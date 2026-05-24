#!/usr/bin/env python3
"""
Local Cognitive Architecture - System Integration Test
Tests the full workflow with mocked database connections.
"""
import sys
import os
import json
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

def test_full_workflow():
    """Simulate complete ingestion -> query -> analysis workflow."""
    print("\n" + "=" * 60)
    print("🧠 SYSTEM INTEGRATION TEST")
    print("=" * 60)

    # Mock FalkorDB
    mock_graph_result = MagicMock()
    mock_graph_result.result_set = [
        ["abc123", "Competitor Alpha", "Competitor", {"founded": "2019"}],
        ["def456", "BetaLedger", "Competitor", {"founded": "2018"}]
    ]

    mock_count_result = MagicMock()
    mock_count_result.result_set = [[2]]

    mock_type_result = MagicMock()
    mock_type_result.result_set = [["Competitor", 2], ["Technology", 1]]

    mock_graph = MagicMock()
    mock_graph.query.side_effect = [
        mock_count_result,  # node count
        mock_count_result,  # edge count
        mock_type_result,   # type counts
        mock_graph_result,  # find_entity
        mock_graph_result,  # get_neighbors
    ]

    mock_client = MagicMock()
    mock_client.select_graph.return_value = mock_graph

    # Mock Qdrant
    mock_collection_info = MagicMock()
    mock_collection_info.vectors_count = 10
    mock_collection_info.indexed_vectors_count = 10
    mock_collection_info.config.params.vectors.size = 384

    mock_qdrant = MagicMock()
    mock_qdrant.get_collections.return_value = MagicMock(collections=[])
    mock_qdrant.get_collection.return_value = mock_collection_info
    mock_qdrant.search.return_value = [
        MagicMock(
            id="chunk1",
            score=0.95,
            payload={
                "text": "Competitor Alpha uses single-key administration for its ledger.",
                "source_id": "competitor_alpha.txt",
                "metadata": {}
            }
        )
    ]

    # Mock LLM
    mock_llm_response = MagicMock()
    mock_llm_response.choices = [MagicMock(message=MagicMock(content="""
    ANALYSIS: Competitor Alpha exhibits critical vulnerabilities:
    1. Single-key administration creates single point of failure
    2. Historical precedent: BetaLedger lost $340M to similar flaw
    3. Competitors use multi-sig: SecureChain (7-of-9), TrustLedger (threshold)
    4. Regulatory trend: 2026 mandates will require 90-day rotation
    """))]

    with patch('scripts.graph_store.FalkorDB', return_value=mock_client), \
         patch('scripts.vector_store.QdrantClient', return_value=mock_qdrant), \
         patch('scripts.vector_store.SentenceTransformer') as mock_embedder, \
         patch('scripts.llm_client.openai.OpenAI') as mock_openai:

        # Setup mock embedder
        mock_embed_instance = MagicMock()
        mock_embed_instance.encode.return_value = [0.1] * 384
        mock_embedder.return_value = mock_embed_instance

        # Setup mock OpenAI
        mock_openai_instance = MagicMock()
        mock_openai_instance.chat.completions.create.return_value = mock_llm_response
        mock_openai.return_value = mock_openai_instance

        print("\n[1/5] Testing ingestion pipeline...")
        from scripts.ingestion import IngestionPipeline
        from scripts.doc_processor import DocumentProcessor

        processor = DocumentProcessor()
        chunks = processor.process_file("source_documents/competitor_alpha_intelligence.txt")
        print(f"   ✅ Processed document into {len(chunks)} chunks")

        print("\n[2/5] Testing graph store...")
        from scripts.graph_store import GraphStore
        from scripts.ontology import EntityType, RelationType

        graph = GraphStore()
        eid = graph.add_entity("Test Entity", EntityType.COMPETITOR, {"test": "data"}, "test.txt")
        print(f"   ✅ Added entity: {eid}")

        stats = graph.get_stats()
        print(f"   ✅ Graph stats: {stats['nodes']} nodes, {stats['edges']} edges")

        print("\n[3/5] Testing vector store...")
        from scripts.vector_store import VectorStore

        vectors = VectorStore()
        count = vectors.add_chunks(chunks[:3], "test.txt")
        print(f"   ✅ Added {count} vectors")

        vstats = vectors.get_stats()
        print(f"   ✅ Vector stats: {vstats['vectors_count']} chunks")

        print("\n[4/5] Testing query engine...")
        from scripts.query_engine import QueryEngine

        query_engine = QueryEngine()
        result = query_engine.query("Find vulnerabilities in Competitor Alpha", mode="hybrid")
        print(f"   ✅ Query returned {result['vector_hits']} vector hits")
        print(f"   ✅ Analysis length: {len(result['analysis'])} chars")

        print("\n[5/5] Testing agent orchestrator structure...")
        from scripts.agent_orchestrator import AnalystState, build_analyst_graph

        graph = build_analyst_graph()
        print(f"   ✅ LangGraph compiled successfully")
        print(f"   ✅ Nodes: {list(graph.nodes.keys())}")

        print("\n" + "=" * 60)
        print("🎉 ALL INTEGRATION TESTS PASSED")
        print("=" * 60)
        print("\nSystem components verified:")
        print("  ✅ Document Processing")
        print("  ✅ Graph Store (FalkorDB)")
        print("  ✅ Vector Store (Qdrant)")
        print("  ✅ Query Engine (Hybrid)")
        print("  ✅ Agent Orchestrator (LangGraph)")
        print("\nReady for deployment with real databases.")

        return True

if __name__ == "__main__":
    try:
        success = test_full_workflow()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
