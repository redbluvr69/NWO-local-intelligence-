
"""
Local Cognitive Architecture - Query Engine
Hybrid retrieval: Graph traversal + Vector semantic search.
"""
import json
from typing import List, Dict, Any, Optional
from scripts.config import CONFIG
from scripts.graph_store import GraphStore
from scripts.vector_store import VectorStore
from scripts.llm_client import LLMClient
from scripts.ontology import ONTOLOGY

class QueryEngine:
    """Intelligent query engine combining graph and vector retrieval."""

    def __init__(self):
        self.graph = GraphStore()
        self.vectors = VectorStore()
        self.llm = LLMClient()

    def _vector_search(self, query: str, limit: int = 10) -> List[Dict]:
        """Retrieve relevant document chunks via semantic search."""
        return self.vectors.search(query, limit=limit)

    def _graph_search(self, query: str, depth: int = 2) -> List[Dict]:
        """Retrieve entities and their neighborhoods from graph (keyword-first)."""
        results = []
        seen_ids = set()
        stopwords = {
            "the", "and", "for", "what", "does", "have", "with", "from",
            "that", "this", "are", "was", "how", "who", "when", "where",
            "find", "vulnerabilities", "vulnerability",
        }

        def add_matches(name: str):
            name = (name or "").strip()
            if not name or name.lower() == "unknown" or len(name) < 2:
                return
            for f in self.graph.find_entity(name):
                if f["id"] in seen_ids:
                    continue
                seen_ids.add(f["id"])
                neighborhood = self.graph.get_neighbors(f["id"], depth=depth)
                results.append({"entity": f, "neighborhood": neighborhood})

        for term in query.replace("?", "").replace(",", " ").split():
            term = term.strip()
            if len(term) < 3 or term.lower() in stopwords:
                continue
            add_matches(term)

        if not results:
            try:
                entities = self.llm.extract_entities(query, ONTOLOGY.get_entity_prompt())
                for ent in entities:
                    add_matches(ent.get("name", ""))
            except Exception:
                pass

        return results

    def _synthesize_context(self, vector_results: List[Dict], 
                           graph_results: List[Dict]) -> str:
        """Merge and deduplicate retrieval results into context string."""
        context_parts = []

        seen_texts = set()
        for vr in vector_results:
            text = vr["text"]
            if text not in seen_texts:
                context_parts.append(f"[Document: {vr['source_id']}]\n{text}")
                seen_texts.add(text)

        if graph_results:
            context_parts.append("\n[KNOWLEDGE GRAPH INSIGHTS]")
            for gr in graph_results[:5]:
                entity = gr["entity"]
                context_parts.append(f"Entity: {entity['name']} ({entity['type']})")
                paths = gr["neighborhood"].get("paths", [])
                for path in paths[:2]:
                    nodes = path.get("nodes", [])
                    if nodes:
                        path_str = " -> ".join(
                            f"{n.get('name', '?')}({n.get('type', '?')})" for n in nodes
                        )
                        context_parts.append(f"  Path: {path_str}")

        return "\n\n---\n\n".join(context_parts)

    def query(self, query_text: str, mode: str = "hybrid") -> Dict[str, Any]:
        """
        Execute intelligent query.

        Modes:
        - "vector": Semantic search only (fastest)
        - "graph": Graph traversal only
        - "hybrid": Combined with synthesis (default)
        - "deep": Multi-hop graph + full context analysis
        """
        print(f"[QueryEngine] Mode: {mode} | Query: {query_text[:80]}...")

        vector_results = []
        graph_results = []

        vector_limit = 5 if mode == "vector" else (15 if mode == "deep" else 8)

        if mode in ("vector", "hybrid", "deep"):
            vector_results = self._vector_search(query_text, limit=vector_limit)
            print(f"[QueryEngine] Vector results: {len(vector_results)}")

        if mode in ("graph", "hybrid", "deep"):
            graph_results = self._graph_search(query_text, depth=3 if mode == "deep" else 2)
            print(f"[QueryEngine] Graph entities found: {len(graph_results)}")

        context = self._synthesize_context(vector_results, graph_results)

        instructions = ""
        if mode == "deep":
            instructions = """
            Perform DEEP ANALYSIS:
            - Trace multi-hop connections across the knowledge graph
            - Identify hidden patterns and structural loopholes
            - Compare entities against historical trends
            """

        max_tokens = 768 if mode == "vector" else CONFIG.llm.analyze_max_tokens
        analysis = self.llm.analyze(context, query_text, instructions, max_tokens=max_tokens)

        return {
            "query": query_text,
            "mode": mode,
            "vector_hits": len(vector_results),
            "graph_entities": len(graph_results),
            "context_length": len(context),
            "analysis": analysis,
            "sources": list(set(v["source_id"] for v in vector_results)),
            "retrieved_chunks": [v["text"][:200] + "..." for v in vector_results[:5]]
        }

    def compare_entities(self, entity_a: str, entity_b: str) -> Dict[str, Any]:
        """Structured comparison between two entities."""
        a_results = self.graph.find_entity(entity_a)
        b_results = self.graph.find_entity(entity_b)

        if not a_results or not b_results:
            return {"error": "One or both entities not found in graph"}

        a_nhood = self.graph.get_neighbors(a_results[0]["id"], depth=2)
        b_nhood = self.graph.get_neighbors(b_results[0]["id"], depth=2)

        context = f"""
        Entity A: {a_results[0]['name']} ({a_results[0]['type']})
        Properties: {json.dumps(a_results[0].get('props', {}), indent=2)}
        Connections: {json.dumps(a_nhood, indent=2)}

        Entity B: {b_results[0]['name']} ({b_results[0]['type']})
        Properties: {json.dumps(b_results[0].get('props', {}), indent=2)}
        Connections: {json.dumps(b_nhood, indent=2)}
        """

        query = (
            f"Compare {entity_a} and {entity_b}. Identify differences, similarities, "
            "competitive advantages, vulnerabilities, and strategic implications."
        )
        analysis = self.llm.analyze(context, query)

        return {
            "entity_a": entity_a,
            "entity_b": entity_b,
            "comparison": analysis,
            "graph_data": {
                "a_connections": len(a_nhood.get("paths", [])),
                "b_connections": len(b_nhood.get("paths", []))
            }
        }

    def find_loopholes(self, target: str) -> Dict[str, Any]:
        """Specialized analysis for finding structural loopholes."""
        query = (
            f"Find all vulnerabilities, weaknesses, loopholes, and structural flaws in {target}. "
            "Consider historical failures, single points of failure, and exploitable patterns."
        )
        return self.query(query, mode="deep")

    def trace_pattern(self, pattern_type: str, entity_name: str) -> Dict[str, Any]:
        """Trace historical patterns related to an entity."""
        query = (
            f"Trace {pattern_type} patterns related to {entity_name}. "
            "Identify causes, effects, and recurring structures across historical data."
        )
        return self.query(query, mode="deep")
