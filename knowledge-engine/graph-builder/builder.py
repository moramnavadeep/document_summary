"""
Knowledge Graph Builder for Neo4j.
Populates document nodes, hierarchical structural relationships, semantic entity nodes, and citation links.
"""

from typing import List, Dict, Any, Optional
import structlog
import os
from ..models import Entity, Relation

logger = structlog.get_logger(__name__)


class GraphBuilder:
    def __init__(self, uri: str = None, user: str = None, password: str = None):
        self.uri = uri or os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = user or os.getenv("NEO4J_USER", "neo4j")
        self.password = password or os.getenv("NEO4J_PASSWORD", "docmind123")
        self._driver = None

    def _get_driver(self):
        if self._driver is None:
            try:
                from neo4j import GraphDatabase
                auth = (self.user, self.password) if self.password and self.password != "none" else None
                self._driver = GraphDatabase.driver(self.uri, auth=auth)
            except Exception as e:
                logger.warning("Neo4j driver initialization failed, using mock graph builder", error=str(e))
                self._driver = "mock"
        return self._driver

    def close(self):
        if self._driver and self._driver != "mock":
            self._driver.close()

    async def build_document_graph(
        self,
        document_id: str,
        document_title: str,
        entities: List[Entity],
        relations: List[Relation],
    ) -> Dict[str, int]:
        driver = self._get_driver()
        if driver == "mock" or driver is None:
            logger.info("Mocking graph build", doc_id=document_id, entities=len(entities), relations=len(relations))
            return {"nodes_created": len(entities) + 1, "edges_created": len(relations)}

        nodes_created = 0
        edges_created = 0

        with driver.session() as session:
            # 1. Create Document Node
            session.run(
                """
                MERGE (d:Document {id: $doc_id})
                ON CREATE SET d.title = $title, d.created_at = datetime()
                ON MATCH SET d.title = $title
                """,
                doc_id=document_id,
                title=document_title,
            )
            nodes_created += 1

            # 2. Create Entity Nodes & link to Document
            for e in entities:
                session.run(
                    """
                    MERGE (e:Entity {name: $name, type: $type})
                    WITH e
                    MATCH (d:Document {id: $doc_id})
                    MERGE (d)-[:MENTIONS {page: $page, confidence: $conf}]->(e)
                    """,
                    name=e.entity_text,
                    type=e.entity_type,
                    doc_id=document_id,
                    page=e.page_number,
                    conf=e.confidence,
                )
                nodes_created += 1
                edges_created += 1

            # 3. Create Semantic Relations between Entities
            for r in relations:
                session.run(
                    """
                    MATCH (e1:Entity {name: $source})
                    MATCH (e2:Entity {name: $target})
                    MERGE (e1)-[rel:RELATION {type: $rel_type, doc_id: $doc_id}]->(e2)
                    ON CREATE SET rel.confidence = $conf, rel.evidence = $evidence
                    """,
                    source=r.source_entity,
                    target=r.target_entity,
                    rel_type=r.relation_type,
                    doc_id=document_id,
                    conf=r.confidence,
                    evidence=r.evidence_text or "",
                )
                edges_created += 1

        logger.info("Built Neo4j document graph", doc_id=document_id, nodes=nodes_created, edges=edges_created)
        return {"nodes_created": nodes_created, "edges_created": edges_created}
