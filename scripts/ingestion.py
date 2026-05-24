"""
Local Cognitive Architecture - Ingestion Pipeline
Orchestrates document ingestion into Graph + Vector stores.
"""
import os
import hashlib
from typing import List, Dict, Any
from scripts.config import CONFIG
from scripts.graph_store import GraphStore
from scripts.vector_store import VectorStore
from scripts.llm_client import LLMClient
from scripts.doc_processor import DocumentProcessor
from scripts.ontology import ONTOLOGY, EntityType, RelationType

class IngestionPipeline:
    """End-to-end ingestion: documents -> chunks -> entities -> graph + vectors."""

    def __init__(self):
        self.config = CONFIG.ingestion
        self.graph = GraphStore()
        self.vectors = VectorStore()
        self.llm = LLMClient()
        self.processor = DocumentProcessor(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap
        )

    def _file_hash(self, file_path: str) -> str:
        """SHA-256 hash for incremental update detection."""
        with open(file_path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()

    def ingest_file(self, file_path: str) -> Dict[str, Any]:
        """Ingest a single document into the system."""
        source_id = os.path.basename(file_path)
        file_hash = self._file_hash(file_path)

        print(f"[Ingestion] Processing: {source_id}")

        # 1. Chunk document
        chunks = self.processor.process_file(file_path)
        print(f"[Ingestion] Created {len(chunks)} chunks")

        # 2. Store vectors
        vector_count = self.vectors.add_chunks(chunks, source_id)
        print(f"[Ingestion] Stored {vector_count} vectors")

        # 3. Extract entities from each chunk and build graph
        entity_count = 0
        relation_count = 0

        for chunk in chunks:
            # Extract entities
            entities = self.llm.extract_entities(
                chunk["text"], 
                ONTOLOGY.get_entity_prompt()
            )

            # Store entities and track IDs
            entity_ids = {}
            for ent in entities:
                try:
                    etype = EntityType(ent.get("type", "Concept"))
                    name = ent.get("name", "Unknown")
                    props = ent.get("properties", {})

                    eid = self.graph.add_entity(name, etype, props, source_id)
                    entity_ids[name] = eid
                    entity_count += 1
                except (ValueError, KeyError):
                    continue

            # Extract relations between entities in this chunk
            if len(entity_ids) >= 2:
                relations = self._extract_relations(chunk["text"], list(entity_ids.keys()))
                for rel in relations:
                    try:
                        from_name = rel.get("from")
                        to_name = rel.get("to")
                        rtype = RelationType(rel.get("type", "DEPENDS_ON"))

                        if from_name in entity_ids and to_name in entity_ids:
                            success = self.graph.add_relation(
                                entity_ids[from_name],
                                entity_ids[to_name],
                                rtype,
                                {"source_chunk": chunk["index"]}
                            )
                            if success:
                                relation_count += 1
                    except (ValueError, KeyError):
                        continue

        return {
            "source_id": source_id,
            "file_hash": file_hash,
            "chunks": len(chunks),
            "vectors": vector_count,
            "entities": entity_count,
            "relations": relation_count,
            "status": "success"
        }

    def _extract_relations(self, text: str, entity_names: List[str]) -> List[Dict]:
        """Extract relations between known entities in text."""
        prompt = f"""Given these entities: {', '.join(entity_names)}

Extract relationships between them from this text. For each relation, provide:
- from: source entity name
- to: target entity name  
- type: one of [DEPLOYS, EXPOSES, INFLUENCED_BY, COMPETES_WITH, DEPENDS_ON, CREATED_BY, PART_OF, LEADS_TO, MITIGATES, EXPLOITS, SIMILAR_TO, CONTRADICTS]

Text: {text}

Return as JSON list."""

        messages = [
            {"role": "system", "content": "You extract relationships between entities. Return only valid JSON."},
            {"role": "user", "content": prompt}
        ]

        try:
            response = self.llm.chat(messages, temperature=0.0)
            import re, json
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return []
        except:
            return []

    def ingest_directory(self, directory: str = None) -> List[Dict[str, Any]]:
        """Ingest all documents in a directory."""
        dir_path = directory or self.config.source_dir
        results = []

        for ext in self.config.supported_extensions:
            for file in os.listdir(dir_path):
                if file.endswith(ext):
                    file_path = os.path.join(dir_path, file)
                    result = self.ingest_file(file_path)
                    results.append(result)

        return results

    def get_stats(self) -> Dict[str, Any]:
        """Get combined store statistics."""
        return {
            "graph": self.graph.get_stats(),
            "vectors": self.vectors.get_stats()
        }
