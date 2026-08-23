"""
Core Data Models for DocMind Knowledge Engine.
Defines entity representations, relation graphs, hybrid search results, and evidence grounding schemas.
"""

from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field
from dataclasses import dataclass, field
import uuid


class Entity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    page_number: int = 1
    entity_type: str
    entity_text: str
    start_char: int = 0
    end_char: int = 0
    confidence: float = 1.0
    canonical_id: Optional[str] = None
    embedding: Optional[List[float]] = None


class Relation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    source_entity: str
    relation_type: str
    target_entity: str
    confidence: float = 1.0
    evidence_text: Optional[str] = None
    page_number: int = 1


class DocumentChunk(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    workspace_id: Optional[str] = None
    page_number: int = 1
    chunk_index: int = 0
    section_heading: Optional[str] = None
    section_level: int = 1
    content: str
    token_count: int = 0
    chunk_type: str = "paragraph"
    metadata: Dict[str, Any] = {}


class SearchResult(BaseModel):
    chunk_id: str
    document_id: str
    page_number: int
    content: str
    score: float
    chunk_type: str = "paragraph"
    section_heading: Optional[str] = None
    metadata: Dict[str, Any] = {}


class GraphContext(BaseModel):
    subgraph_nodes: List[Dict[str, Any]] = []
    subgraph_edges: List[Dict[str, Any]] = []
    textual_summary: str = ""
    entities_involved: List[str] = []


class GraphRAGResult(BaseModel):
    query: str
    retrieved_chunks: List[SearchResult] = []
    graph_context: Optional[GraphContext] = None
    combined_prompt_context: str = ""


class EvidenceResult(BaseModel):
    chunk_id: str
    document_id: str
    page_number: int
    paragraph_index: int
    text_snippet: str
    similarity_score: float
    citation_label: str  # e.g. "[Page 14, Paragraph 3]"


class VerificationResult(BaseModel):
    claim: str
    is_supported: bool
    confidence_score: float
    supporting_evidence: List[EvidenceResult] = []
    contradicting_evidence: List[EvidenceResult] = []


class ReasoningPath(BaseModel):
    start_entity: str
    end_entity: str
    path_nodes: List[str]
    path_relations: List[str]
    hops: int
    natural_language_explanation: str
