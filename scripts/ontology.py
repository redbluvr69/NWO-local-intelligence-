"""
Local Cognitive Architecture - Ontology Schema
Defines the semantic layer: entities, relations, and constraints.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class EntityType(str, Enum):
    COMPETITOR = "Competitor"
    TECHNOLOGY = "Technology"
    VULNERABILITY = "Vulnerability"
    HISTORICAL_TREND = "HistoricalTrend"
    PERSON = "Person"
    ORGANIZATION = "Organization"
    DOCUMENT = "Document"
    CONCEPT = "Concept"
    EVENT = "Event"
    PRODUCT = "Product"
    MARKET = "Market"

class RelationType(str, Enum):
    DEPLOYS = "DEPLOYS"
    EXPOSES = "EXPOSES"
    INFLUENCED_BY = "INFLUENCED_BY"
    COMPETES_WITH = "COMPETES_WITH"
    DEPENDS_ON = "DEPENDS_ON"
    CREATED_BY = "CREATED_BY"
    PART_OF = "PART_OF"
    LEADS_TO = "LEADS_TO"
    MITIGATES = "MITIGATES"
    EXPLOITS = "EXPLOITS"
    SIMILAR_TO = "SIMILAR_TO"
    CONTRADICTS = "CONTRADICTS"

class OntologySchema(BaseModel):
    """Master schema that constrains extraction and graph structure."""

    # Entity definitions with extraction patterns
    entities: Dict[EntityType, Dict[str, Any]] = Field(default_factory=dict)

    # Relation definitions with domain/range constraints
    relations: Dict[RelationType, Dict[str, Any]] = Field(default_factory=dict)

    def __init__(self, **data):
        super().__init__(**data)
        self._build_default_schema()

    def _build_default_schema(self):
        """Build the default intelligence analysis ontology."""
        self.entities = {
            EntityType.COMPETITOR: {
                "description": "A business competitor or rival organization",
                "properties": ["name", "founded_year", "headquarters", "market_cap", "employees"],
                "extraction_hints": ["company", "firm", "startup", "enterprise", "rival"]
            },
            EntityType.TECHNOLOGY: {
                "description": "A technology, framework, or technical system",
                "properties": ["name", "type", "version", "license", "maturity"],
                "extraction_hints": ["software", "platform", "framework", "protocol", "algorithm"]
            },
            EntityType.VULNERABILITY: {
                "description": "A security weakness, flaw, or structural loophole",
                "properties": ["name", "severity", "cve_id", "attack_vector", "impact"],
                "extraction_hints": ["vulnerability", "flaw", "weakness", "loophole", "exploit", "bug", "risk"]
            },
            EntityType.HISTORICAL_TREND: {
                "description": "A historical pattern or market trend",
                "properties": ["name", "time_period", "domain", "magnitude"],
                "extraction_hints": ["trend", "pattern", "history", "evolution", "shift", "movement"]
            },
            EntityType.PERSON: {
                "description": "An individual human actor",
                "properties": ["name", "role", "affiliation", "expertise"],
                "extraction_hints": ["CEO", "founder", "researcher", "analyst", "engineer"]
            },
            EntityType.ORGANIZATION: {
                "description": "Any organized group or institution",
                "properties": ["name", "type", "founded", "location"],
                "extraction_hints": ["organization", "institution", "agency", "department"]
            },
            EntityType.DOCUMENT: {
                "description": "A source document or information artifact",
                "properties": ["title", "author", "date", "source_type"],
                "extraction_hints": ["report", "paper", "article", "document", "file"]
            },
            EntityType.CONCEPT: {
                "description": "An abstract idea or theoretical construct",
                "properties": ["name", "domain", "definition"],
                "extraction_hints": ["concept", "theory", "model", "paradigm", "principle"]
            },
            EntityType.EVENT: {
                "description": "A specific occurrence or incident",
                "properties": ["name", "date", "location", "significance"],
                "extraction_hints": ["event", "incident", "breach", "launch", "merger"]
            },
            EntityType.PRODUCT: {
                "description": "A commercial product or service offering",
                "properties": ["name", "version", "release_date", "category"],
                "extraction_hints": ["product", "service", "offering", "solution", "tool"]
            },
            EntityType.MARKET: {
                "description": "A market segment or industry vertical",
                "properties": ["name", "size", "growth_rate", "region"],
                "extraction_hints": ["market", "industry", "sector", "vertical", "niche"]
            }
        }

        self.relations = {
            RelationType.DEPLOYS: {
                "description": "Entity deploys or uses a technology",
                "domain": [EntityType.COMPETITOR, EntityType.ORGANIZATION, EntityType.PERSON],
                "range": [EntityType.TECHNOLOGY],
                "extraction_hints": ["uses", "deploys", "implements", "adopts", "runs"]
            },
            RelationType.EXPOSES: {
                "description": "Entity reveals or creates a vulnerability",
                "domain": [EntityType.TECHNOLOGY, EntityType.PRODUCT, EntityType.COMPETITOR],
                "range": [EntityType.VULNERABILITY],
                "extraction_hints": ["exposes", "creates", "introduces", "reveals", "leads to"]
            },
            RelationType.INFLUENCED_BY: {
                "description": "Entity is shaped by a historical trend or event",
                "domain": [EntityType.COMPETITOR, EntityType.TECHNOLOGY, EntityType.MARKET],
                "range": [EntityType.HISTORICAL_TREND, EntityType.EVENT, EntityType.CONCEPT],
                "extraction_hints": ["influenced by", "shaped by", "driven by", "caused by", "result of"]
            },
            RelationType.COMPETES_WITH: {
                "description": "Entity competes against another entity",
                "domain": [EntityType.COMPETITOR, EntityType.PRODUCT, EntityType.ORGANIZATION],
                "range": [EntityType.COMPETITOR, EntityType.PRODUCT, EntityType.ORGANIZATION],
                "extraction_hints": ["competes with", "rivals", "vs", "against", "challenger to"]
            },
            RelationType.DEPENDS_ON: {
                "description": "Entity relies on another entity",
                "domain": [EntityType.TECHNOLOGY, EntityType.PRODUCT, EntityType.COMPETITOR],
                "range": [EntityType.TECHNOLOGY, EntityType.ORGANIZATION, EntityType.CONCEPT],
                "extraction_hints": ["depends on", "relies on", "requires", "needs", "built on"]
            },
            RelationType.CREATED_BY: {
                "description": "Entity was created by another entity",
                "domain": [EntityType.TECHNOLOGY, EntityType.PRODUCT, EntityType.CONCEPT],
                "range": [EntityType.PERSON, EntityType.ORGANIZATION, EntityType.COMPETITOR],
                "extraction_hints": ["created by", "developed by", "authored by", "founded by"]
            },
            RelationType.PART_OF: {
                "description": "Entity is part of a larger entity",
                "domain": [EntityType.TECHNOLOGY, EntityType.PRODUCT, EntityType.MARKET],
                "range": [EntityType.ORGANIZATION, EntityType.MARKET, EntityType.CONCEPT],
                "extraction_hints": ["part of", "component of", "belongs to", "within", "subset of"]
            },
            RelationType.LEADS_TO: {
                "description": "Entity causes or leads to another entity",
                "domain": [EntityType.VULNERABILITY, EntityType.EVENT, EntityType.HISTORICAL_TREND],
                "range": [EntityType.EVENT, EntityType.VULNERABILITY, EntityType.CONCEPT],
                "extraction_hints": ["leads to", "causes", "results in", "triggers", "cascades to"]
            },
            RelationType.MITIGATES: {
                "description": "Entity reduces or mitigates another entity",
                "domain": [EntityType.TECHNOLOGY, EntityType.CONCEPT],
                "range": [EntityType.VULNERABILITY, EntityType.VULNERABILITY],
                "extraction_hints": ["mitigates", "reduces", "prevents", "protects against", "fixes"]
            },
            RelationType.EXPLOITS: {
                "description": "Entity takes advantage of a vulnerability",
                "domain": [EntityType.COMPETITOR, EntityType.PERSON, EntityType.TECHNOLOGY],
                "range": [EntityType.VULNERABILITY],
                "extraction_hints": ["exploits", "leverages", "takes advantage of", "abuses"]
            },
            RelationType.SIMILAR_TO: {
                "description": "Entity is similar to another entity",
                "domain": [EntityType.TECHNOLOGY, EntityType.PRODUCT, EntityType.CONCEPT],
                "range": [EntityType.TECHNOLOGY, EntityType.PRODUCT, EntityType.CONCEPT],
                "extraction_hints": ["similar to", "like", "comparable to", "analogous to", "equivalent to"]
            },
            RelationType.CONTRADICTS: {
                "description": "Entity contradicts or opposes another entity",
                "domain": [EntityType.CONCEPT, EntityType.HISTORICAL_TREND, EntityType.EVENT],
                "range": [EntityType.CONCEPT, EntityType.HISTORICAL_TREND, EntityType.EVENT],
                "extraction_hints": ["contradicts", "opposes", "conflicts with", "disputes", "refutes"]
            }
        }

    def get_entity_prompt(self) -> str:
        """Generate extraction prompt for entities."""
        lines = ["Extract entities from the text. Valid entity types:"]
        for etype, info in self.entities.items():
            lines.append(f"  - {etype.value}: {info['description']} (hints: {', '.join(info['extraction_hints'])})")
        return "\n".join(lines)

    def get_relation_prompt(self) -> str:
        """Generate extraction prompt for relations."""
        lines = ["Extract relations between entities. Valid relation types:"]
        for rtype, info in self.relations.items():
            lines.append(f"  - {rtype.value}: {info['description']} (hints: {', '.join(info['extraction_hints'])})")
        return "\n".join(lines)

# Global ontology instance
ONTOLOGY = OntologySchema()
