
"""
Local Cognitive Architecture - Graph Store
FalkorDB wrapper for ontology-driven knowledge graph operations.
"""
import json
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from falkordb import FalkorDB
from scripts.config import CONFIG
from scripts.ontology import ONTOLOGY, EntityType, RelationType

class GraphStore:
    """Manages the knowledge graph in FalkorDB."""

    def __init__(self):
        self.config = CONFIG.db
        self.client = FalkorDB(
            host=self.config.falkor_host,
            port=self.config.falkor_port,
            password=self.config.falkor_password
        )
        self.graph = self.client.select_graph(self.config.falkor_graph_name)
        self._ensure_schema()

    def _ensure_schema(self):
        """Create graph constraints and indexes."""
        try:
            for entity_type in EntityType:
                self.graph.query(f"CREATE INDEX ON :{entity_type.value}(name)")
        except Exception:
            pass  # Indexes may already exist

    def _entity_hash(self, name: str, etype: str, source: str) -> str:
        """Generate unique hash for entity deduplication."""
        return hashlib.sha256(f"{name.lower().strip()}:{etype}:{source}".encode()).hexdigest()[:16]

    def _sanitize_properties(self, properties: Dict[str, Any]) -> Dict[str, Any]:
        """Flatten values so FalkorDB only stores scalar properties."""
        clean = {}
        for key, value in (properties or {}).items():
            if isinstance(value, (str, int, float, bool)) or value is None:
                clean[key] = value
            elif isinstance(value, (dict, list)):
                clean[key] = json.dumps(value)
            else:
                clean[key] = str(value)
        return clean

    def add_entity(self, name: str, entity_type: EntityType, properties: Dict[str, Any], 
                   source_id: str = "unknown") -> str:
        """Add or merge an entity node."""
        entity_id = self._entity_hash(name, entity_type.value, source_id)

        props = {
            "id": entity_id,
            "name": name,
            "type": entity_type.value,
            "source_id": source_id,
            **self._sanitize_properties(properties),
        }

        set_clauses = []
        for k in props:
            set_clauses.append(f"n.{k} = ${k}")
        set_str = ", ".join(set_clauses)

        query = f"""
        MERGE (n:{entity_type.value} {{id: $id}})
        ON CREATE SET {set_str}
        ON MATCH SET n.last_seen = timestamp()
        RETURN n.id as node_id
        """

        result = self.graph.query(query, props)
        return entity_id

    def add_relation(self, from_id: str, to_id: str, relation: RelationType,
                     properties: Dict[str, Any] = None) -> bool:
        """Add a directed relationship between two entities."""
        props = properties or {}
        props["relation_type"] = relation.value

        set_clauses = []
        for k in props:
            set_clauses.append(f"r.{k} = ${k}")
        set_str = ", ".join(set_clauses)

        query = f"""
        MATCH (a {{id: $from_id}}), (b {{id: $to_id}})
        MERGE (a)-[r:{relation.value}]->(b)
        ON CREATE SET {set_str}
        ON MATCH SET r.last_seen = timestamp()
        RETURN type(r) as relation_type
        """

        params = {"from_id": from_id, "to_id": to_id, **props}

        try:
            self.graph.query(query, params)
            return True
        except Exception as e:
            print(f"[GraphStore] Relation error: {e}")
            return False

    def find_entity(self, name: str, entity_type: Optional[EntityType] = None) -> List[Dict]:
        """Search for entities by name."""
        name = (name or "").strip()
        if not name or name.lower() == "unknown":
            return []
        if entity_type:
            query = f"""
            MATCH (n:{entity_type.value})
            WHERE n.name CONTAINS $name
            RETURN n.id as id, n.name as name, n.type as type, properties(n) as props
            """
        else:
            query = """
            MATCH (n)
            WHERE n.name CONTAINS $name
            RETURN n.id as id, n.name as name, n.type as type, properties(n) as props
            """

        result = self.graph.query(query, {"name": name})

        output = []
        for row in result.result_set:
            output.append({
                "id": row[0],
                "name": row[1],
                "type": row[2],
                "props": row[3] if len(row) > 3 else {}
            })
        return output

    def get_neighbors(self, entity_id: str, depth: int = 1) -> Dict:
        """Get neighborhood of an entity up to specified depth."""
        depth = min(max(int(depth), 1), 3)
        query = f"""
        MATCH path = (n {{id: $entity_id}})-[*1..{depth}]-(m)
        RETURN nodes(path), relationships(path)
        LIMIT 30
        """
        result = self.graph.query(query, {"entity_id": entity_id})

        paths = []
        for row in result.result_set:
            raw_nodes = row[0] if len(row) > 0 else []
            raw_rels = row[1] if len(row) > 1 else []
            nodes = []
            for node in raw_nodes:
                props = getattr(node, "properties", None) or {}
                if isinstance(props, dict):
                    nodes.append({
                        "id": props.get("id"),
                        "name": props.get("name"),
                        "type": props.get("type"),
                    })
            rels = []
            for rel in raw_rels:
                rels.append({"type": str(getattr(rel, "relation", type(rel).__name__))})
            paths.append({"nodes": nodes, "rels": rels})
        return {"paths": paths}

    def execute_cypher(self, query: str, params: Dict = None) -> List[Dict]:
        """Execute raw Cypher query."""
        result = self.graph.query(query, params or {})

        output = []
        for row in result.result_set:
            if hasattr(result, "header") and result.header:
                record = {}
                for i, col in enumerate(result.header):
                    key = col[0] if isinstance(col, (list, tuple)) else col
                    record[key] = row[i] if i < len(row) else None
                output.append(record)
            else:
                output.append({"value": row})
        return output

    def get_community_summary(self) -> List[Dict]:
        """Get high-level community structure."""
        query = """
        MATCH (n)
        WITH n.type as community, count(n) as size, collect(n.name) as members
        RETURN community, size, members[0..20] as sample_members
        ORDER BY size DESC
        """
        result = self.graph.query(query)

        output = []
        for row in result.result_set:
            output.append({
                "community": row[0],
                "size": row[1],
                "sample_members": row[2] if len(row) > 2 else []
            })
        return output

    def get_stats(self) -> Dict[str, Any]:
        """Get graph statistics."""
        node_result = self.graph.query("MATCH (n) RETURN count(n) as count")
        edge_result = self.graph.query("MATCH ()-[r]->() RETURN count(r) as count")

        node_count = node_result.result_set[0][0] if node_result.result_set else 0
        edge_count = edge_result.result_set[0][0] if edge_result.result_set else 0

        type_result = self.graph.query("""
            MATCH (n)
            RETURN n.type as type, count(n) as count
            ORDER BY count DESC
        """)

        type_counts = []
        for row in type_result.result_set:
            type_counts.append({"type": row[0], "count": row[1]})

        return {
            "nodes": node_count,
            "edges": edge_count,
            "entity_types": type_counts
        }

    def clear_graph(self):
        """WARNING: Delete all data in graph."""
        self.graph.query("MATCH (n) DETACH DELETE n")
        print("[GraphStore] Graph cleared.")
