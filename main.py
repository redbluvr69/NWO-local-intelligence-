
#!/usr/bin/env python3
"""
Local Cognitive Architecture - Main CLI
Command-line interface for the intelligence platform.
"""
import sys
import os
import json
import argparse
from pathlib import Path

# Add scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from scripts.config import CONFIG
from scripts.ingestion import IngestionPipeline
from scripts.query_engine import QueryEngine
from scripts.agent_orchestrator import run_intelligence_analysis
from scripts.web_research import WebResearchTool
from scripts.graph_store import GraphStore

class IntelligencePlatformCLI:
    """Main command-line interface for the cognitive architecture."""

    def __init__(self):
        self.ingestion = IngestionPipeline()
        self.query = QueryEngine()
        self.web = WebResearchTool()

    def cmd_ingest(self, path: str = None):
        """Ingest documents into the knowledge base."""
        target = path or CONFIG.ingestion.source_dir

        if os.path.isfile(target):
            result = self.ingestion.ingest_file(target)
            print(f"\n✅ Ingested: {result['source_id']}")
            print(f"   Chunks: {result['chunks']} | Entities: {result['entities']} | Relations: {result['relations']}")

        elif os.path.isdir(target):
            results = self.ingestion.ingest_directory(target)
            print(f"\n✅ Ingested {len(results)} documents:")
            for r in results:
                print(f"   {r['source_id']}: {r['chunks']} chunks, {r['entities']} entities, {r['relations']} relations")

        else:
            print(f"❌ Path not found: {target}")
            return

        # Show stats
        stats = self.ingestion.get_stats()
        print(f"\n📊 Knowledge Base Stats:")
        print(f"   Graph: {stats['graph']['nodes']} nodes, {stats['graph']['edges']} edges")
        print(f"   Vectors: {stats['vectors']['vectors_count']} chunks")

    def cmd_query(self, query_text: str, mode: str = "hybrid"):
        """Query the knowledge base."""
        result = self.query.query(query_text, mode=mode)

        print(f"\n🔍 QUERY: {result['query']}")
        print(f"   Mode: {result['mode']} | Vector hits: {result['vector_hits']} | Graph entities: {result['graph_entities']}")
        print(f"\n📋 ANALYSIS:\n{result['analysis']}")
        print(f"\n📚 Sources: {', '.join(result['sources'])}")

    def cmd_analyze(self, query: str, iterations: int = None):
        """Run deep intelligence analysis with agent orchestration."""
        result = run_intelligence_analysis(query, max_iterations=iterations)

        print(f"\n{'='*60}")
        print(f"🧠 INTELLIGENCE ANALYSIS COMPLETE")
        print(f"{'='*60}")
        print(f"Iterations: {result['iterations']}")
        print(f"Confidence: {result['confidence']:.2f}")
        print(f"\n📋 FINAL REPORT:\n{result['report']}")

        if result['loopholes']:
            print(f"\n🎯 LOOPHOLES FOUND:")
            for i, loophole in enumerate(result['loopholes'], 1):
                print(f"   {i}. {loophole[:200]}...")

        if result['patterns']:
            print(f"\n📊 PATTERNS IDENTIFIED:")
            for i, pattern in enumerate(result['patterns'], 1):
                print(f"   {i}. {pattern[:200]}...")

        # Save report
        self._save_report(result)

    def cmd_research(self, topic: str, save: bool = True):
        """Conduct web research and optionally save for ingestion."""
        result = self.web.research_topic(topic)

        print(f"\n🔬 WEB RESEARCH: {result['topic']}")
        print(f"Queries: {len(result['queries_used'])}")
        print(f"Pages fetched: {result['pages_fetched']}")
        print(f"\n📋 SYNTHESIS:\n{result['synthesis']}")

        if save:
            filepath = self.web.save_to_documents(result)
            print(f"\n💾 Saved to: {filepath}")
            print("Run 'ingest' to add to knowledge base.")

    def cmd_compare(self, entity_a: str, entity_b: str):
        """Compare two entities from the knowledge graph."""
        result = self.query.compare_entities(entity_a, entity_b)

        if "error" in result:
            print(f"❌ {result['error']}")
            return

        print(f"\n⚖️ COMPARISON: {result['entity_a']} vs {result['entity_b']}")
        print(f"Graph connections: A={result['graph_data']['a_connections']}, B={result['graph_data']['b_connections']}")
        print(f"\n📋 ANALYSIS:\n{result['comparison']}")

    def cmd_stats(self):
        """Show system statistics."""
        stats = self.ingestion.get_stats()

        print(f"\n📊 SYSTEM STATISTICS")
        print(f"{'='*40}")
        print(f"GRAPH DATABASE (FalkorDB):")
        print(f"   Total nodes: {stats['graph']['nodes']}")
        print(f"   Total edges: {stats['graph']['edges']}")
        print(f"   Entity types:")
        for et in stats['graph']['entity_types']:
            print(f"      {et['type']}: {et['count']}")

        print(f"\nVECTOR STORE (Qdrant):")
        print(f"   Total chunks: {stats['vectors']['vectors_count']}")
        print(f"   Dimension: {stats['vectors']['dimension']}")

    def cmd_clear(self):
        """Clear all data (WARNING: destructive)."""
        confirm = input("⚠️  This will DELETE all graph and vector data. Type 'DELETE' to confirm: ")
        if confirm == "DELETE":
            self.ingestion.graph.clear_graph()
            print("✅ Graph cleared.")
        else:
            print("❌ Cancelled.")

    def _save_report(self, result: dict):
        """Save analysis report to disk."""
        os.makedirs("./reports", exist_ok=True)
        filename = f"report_{result['query'][:30].replace(' ', '_')}.json"
        filepath = os.path.join("./reports", filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Report saved to: {filepath}")

def main():
    parser = argparse.ArgumentParser(
        description="Local Cognitive Architecture - Intelligence Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py ingest ./source_documents/
  python main.py query "Find vulnerabilities in competitor Alpha"
  python main.py analyze "Analyze blockchain security loopholes" --iterations 5
  python main.py research "quantum computing threats to cryptography"
  python main.py compare "Bitcoin" "Ethereum"
  python main.py stats
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Ingest
    ingest_parser = subparsers.add_parser('ingest', help='Ingest documents')
    ingest_parser.add_argument('path', nargs='?', help='File or directory to ingest')

    # Query
    query_parser = subparsers.add_parser('query', help='Query knowledge base')
    query_parser.add_argument('query_text', help='Query string')
    query_parser.add_argument('--mode', choices=['vector', 'graph', 'hybrid', 'deep'], 
                             default='hybrid', help='Retrieval mode')

    # Analyze
    analyze_parser = subparsers.add_parser('analyze', help='Deep intelligence analysis')
    analyze_parser.add_argument('query', help='Analysis query')
    analyze_parser.add_argument('--iterations', '-i', type=int, help='Max iterations')

    # Research
    research_parser = subparsers.add_parser('research', help='Web research')
    research_parser.add_argument('topic', help='Research topic')
    research_parser.add_argument('--no-save', action='store_true', help='Don\'t save to documents')

    # Compare
    compare_parser = subparsers.add_parser('compare', help='Compare entities')
    compare_parser.add_argument('entity_a', help='First entity')
    compare_parser.add_argument('entity_b', help='Second entity')

    # Stats
    subparsers.add_parser('stats', help='Show system statistics')

    # Clear
    subparsers.add_parser('clear', help='Clear all data (destructive)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    cli = IntelligencePlatformCLI()

    if args.command == 'ingest':
        cli.cmd_ingest(args.path)
    elif args.command == 'query':
        cli.cmd_query(args.query_text, args.mode)
    elif args.command == 'analyze':
        cli.cmd_analyze(args.query, args.iterations)
    elif args.command == 'research':
        cli.cmd_research(args.topic, save=not args.no_save)
    elif args.command == 'compare':
        cli.cmd_compare(args.entity_a, args.entity_b)
    elif args.command == 'stats':
        cli.cmd_stats()
    elif args.command == 'clear':
        cli.cmd_clear()

if __name__ == "__main__":
    main()
