#!/usr/bin/env python3
"""
Local Cognitive Architecture - Quick Demo
Demonstrates core functionality without requiring Docker infrastructure.
Uses in-memory fallback modes for databases.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from scripts.config import CONFIG
from scripts.ontology import ONTOLOGY, EntityType, RelationType
from scripts.doc_processor import DocumentProcessor
from scripts.llm_client import LLMClient

def demo_ontology():
    """Show ontology schema."""
    print("=" * 60)
    print("ONTOLOGY SCHEMA")
    print("=" * 60)

    print("\nEntity Types:")
    for etype, info in ONTOLOGY.entities.items():
        print(f"  - {etype.value}: {info['description']}")
        print(f"    Properties: {', '.join(info['properties'])}")

    print("\nRelation Types:")
    for rtype, info in ONTOLOGY.relations.items():
        print(f"  - {rtype.value}: {info['description']}")
        print(f"    Domain: {[e.value for e in info['domain']]} -> Range: {[e.value for e in info['range']]}")

def demo_document_processing():
    """Demonstrate document chunking."""
    print("\n" + "=" * 60)
    print("DOCUMENT PROCESSING")
    print("=" * 60)

    processor = DocumentProcessor(chunk_size=200, chunk_overlap=50)

    sample_text = """
    Competitor Alpha was founded in 2019 following the global data privacy shift. 
    They deploy an immutable distributed ledger technology to store financial transactions. 
    However, this technology relies on single-key administration, creating a critical security 
    vulnerability that could lead to unauthorized system access. In 2021, a similar company 
    called BetaLedger suffered a $340M breach due to compromised admin credentials.
    """

    chunks = processor.chunk_text(sample_text, "demo_doc")

    print(f"\nInput text: {len(sample_text)} chars")
    print(f"Generated {len(chunks)} chunks:\n")

    for i, chunk in enumerate(chunks):
        print(f"Chunk {i+1} ({chunk['metadata']['char_length']} chars):")
        print(f"  {chunk['text'][:150]}...")
        print()

def demo_llm_client():
    """Test LLM connection."""
    print("=" * 60)
    print("LLM CLIENT TEST")
    print("=" * 60)

    try:
        llm = LLMClient()

        messages = [
            {"role": "system", "content": "You are a test assistant. Respond with exactly: 'LLM is working correctly.'"},
            {"role": "user", "content": "Test connection."}
        ]

        print(f"\nConnecting to: {llm.base_url}")
        print(f"Model: {llm.model}")
        print("\nSending test prompt...")

        response = llm.chat(messages, max_tokens=50)
        print(f"Response: {response.strip()}")

    except Exception as e:
        print(f"\nLLM connection failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure Ollama is running: ollama serve")
        print("  2. Check model is pulled: ollama pull llama3.1:8b")
        print("  3. Verify .env configuration")

def demo_entity_extraction():
    """Demonstrate entity extraction."""
    print("\n" + "=" * 60)
    print("ENTITY EXTRACTION")
    print("=" * 60)

    sample_text = """
    Tesla Inc. competes with Rivian Automotive in the electric vehicle market. 
    Tesla was founded by Elon Musk and deploys autonomous driving technology. 
    This technology exposes a vulnerability in sensor fusion that could be exploited 
    by adversarial attacks. The 2021 chip shortage influenced both companies' production.
    """

    print(f"\nInput text:\n{sample_text}\n")

    try:
        llm = LLMClient()
        entities = llm.extract_entities(sample_text, ONTOLOGY.get_entity_prompt())

        print(f"\nExtracted {len(entities)} entities:")
        for ent in entities:
            print(f"  - {ent.get('name', 'Unknown')} ({ent.get('type', 'Unknown')})")
    except Exception as e:
        print(f"\nExtraction failed: {e}")
        print("(Requires running LLM backend)")

def main():
    """Run all demos."""
    print("\n" + "=" * 60)
    print("LOCAL COGNITIVE ARCHITECTURE - QUICK DEMO")
    print("=" * 60)
    print("\nThis demo shows core functionality without Docker databases.")
    print("For full functionality, run: docker compose up -d")
    print("=" * 60)

    demo_ontology()
    demo_document_processing()
    demo_llm_client()
    demo_entity_extraction()

    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    main()
