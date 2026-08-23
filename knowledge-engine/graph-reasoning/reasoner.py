"""
Graph Reasoning module.
Performs multi-hop path exploration, shortest path traversal, and hypothesis contradiction verification.
"""

from typing import List, Optional
import structlog
from ..models import ReasoningPath
from ..graph-builder.builder import GraphBuilder

logger = structlog.get_logger(__name__)


class GraphReasoner:
    def __init__(self, graph_builder: GraphBuilder):
        self.graph_builder = graph_builder

    def find_reasoning_paths(
        self,
        start_entity: str,
        end_entity: str,
        max_hops: int = 3,
    ) -> List[ReasoningPath]:
        driver = self.graph_builder._get_driver()
        paths: List[ReasoningPath] = []

        if not driver or driver == "mock":
            return [
                ReasoningPath(
                    start_entity=start_entity,
                    end_entity=end_entity,
                    path_nodes=[start_entity, end_entity],
                    path_relations=["directly_related"],
                    hops=1,
                    natural_language_explanation=f"{start_entity} is directly connected to {end_entity}.",
                )
            ]

        try:
            with driver.session() as session:
                cypher = f"""
                MATCH p = shortestPath((e1:Entity {{name: $start}})-[*..{max_hops}]-(e2:Entity {{name: $end}}))
                RETURN [n in nodes(p) | n.name] AS node_names,
                       [r in relationships(p) | type(r)] AS rel_types,
                       length(p) AS hops
                LIMIT 5
                """
                records = session.run(cypher, start=start_entity, end=end_entity)
                for rec in records:
                    nodes = rec["node_names"]
                    rels = rec["rel_types"]
                    hops = rec["hops"]

                    explanation_steps = []
                    for i in range(len(rels)):
                        explanation_steps.append(f"{nodes[i]} -> ({rels[i]}) -> {nodes[i+1]}")

                    paths.append(
                        ReasoningPath(
                            start_entity=start_entity,
                            end_entity=end_entity,
                            path_nodes=nodes,
                            path_relations=rels,
                            hops=hops,
                            natural_language_explanation="; ".join(explanation_steps),
                        )
                    )
        except Exception as e:
            logger.error("Graph reasoning path search failed", error=str(e))

        return paths
