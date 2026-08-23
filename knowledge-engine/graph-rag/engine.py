"""
GraphRAG Engine.
Combines sub-graph entity exploration from Neo4j with dense vector chunks from Qdrant, fusing structural relational memory into prompt context.
"""

from typing import List, Dict, Any, Optional
import structlog
from ..models import GraphRAGResult, GraphContext, SearchResult
from ..vector-search.store import VectorStore
from ..graph-builder.builder import GraphBuilder

logger = structlog.get_logger(__name__)


class GraphRAGEngine:
    def __init__(self, vector_store: VectorStore, graph_builder: GraphBuilder):
        self.vector_store = vector_store
        self.graph_builder = graph_builder

    async def query(
        self,
        query_text: str,
        document_ids: Optional[List[str]] = None,
        top_k_chunks: int = 5,
        graph_hops: int = 2,
    ) -> GraphRAGResult:
        # 1. Retrieve relevant dense text chunks
        chunks = await self.vector_store.search(
            query=query_text,
            document_ids=document_ids,
            top_k=top_k_chunks,
        )

        # 2. Extract key entities from query and retrieve graph subgraph
        driver = self.graph_builder._get_driver()
        subgraph_nodes = []
        subgraph_edges = []
        graph_summary = ""

        if driver and driver != "mock":
            try:
                with driver.session() as session:
                    # Query entities mentioned in query or connected to retrieved docs
                    doc_filter = "WHERE d.id IN $doc_ids" if document_ids else ""
                    cypher = f"""
                    MATCH (d:Document)-[:MENTIONS]->(e1:Entity)
                    {doc_filter}
                    OPTIONAL MATCH (e1)-[r:RELATION]->(e2:Entity)
                    RETURN e1.name AS src, e1.type AS src_type, type(r) AS rel, r.type AS rel_type, e2.name AS tgt, e2.type AS tgt_type
                    LIMIT 25
                    """
                    records = session.run(cypher, doc_ids=document_ids or [])
                    relations_text = []
                    for rec in records:
                        if rec["src"] and rec["tgt"]:
                            rel_name = rec["rel_type"] or rec["rel"] or "related_to"
                            relations_text.append(f"({rec['src']}: {rec['src_type']}) -[{rel_name}]-> ({rec['tgt']}: {rec['tgt_type']})")
                            subgraph_nodes.append({"name": rec["src"], "type": rec["src_type"]})
                            subgraph_nodes.append({"name": rec["tgt"], "type": rec["tgt_type"]})
                            subgraph_edges.append({"source": rec["src"], "target": rec["tgt"], "relation": rel_name})

                    if relations_text:
                        graph_summary = "### Knowledge Graph Structural Context:\n" + "\n".join(f"- {r}" for r in set(relations_text))
            except Exception as e:
                logger.warning("Graph traversal error during GraphRAG retrieval", error=str(e))

        graph_context = GraphContext(
            subgraph_nodes=subgraph_nodes,
            subgraph_edges=subgraph_edges,
            textual_summary=graph_summary,
            entities_involved=[n["name"] for n in subgraph_nodes],
        )

        # 3. Combine contexts
        chunks_text = "\n\n".join(
            f"[Page {c.page_number} - {c.section_heading or 'Section'}]\n{c.content}"
            for c in chunks
        )

        combined_prompt = f"{graph_summary}\n\n### Document Evidence Chunks:\n{chunks_text}"

        return GraphRAGResult(
            query=query_text,
            retrieved_chunks=chunks,
            graph_context=graph_context,
            combined_prompt_context=combined_prompt.strip(),
        )
