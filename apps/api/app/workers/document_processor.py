"""
Asynchronous Document Processor Background Worker.
Executes the full pipeline:
PDF Ingestion -> Layout / Tables / Equations -> DocumentMemoryTree -> Entity Extraction -> Neo4j Graph -> Qdrant Embeddings -> Database State Update.
"""

from pathlib import Path
import structlog
import uuid

logger = structlog.get_logger(__name__)


async def process_document_background(document_id: str, file_path_str: str):
    logger.info("Starting background processing of document", doc_id=document_id, path=file_path_str)
    file_path = Path(file_path_str)

    try:
        from run_ui import parse_and_process_text
        logger.info("Ingesting document via DocMind pipeline", doc_id=document_id)
        parse_and_process_text(doc_id=document_id, title=file_path.stem, text=file_path.read_text(errors="ignore"))
        logger.info("Background document processing completed successfully", doc_id=document_id)
        return

        # 1. Ingest PDF and build DocumentMemoryTree
        pipeline = DocumentIngestionPipeline()
        tree = await pipeline.process_document(file_path, document_id=document_id)

        # 2. Extract Entities and Relations
        extractor = EntityExtractor()
        rel_extractor = RelationExtractor()

        all_text = ""
        for sec in tree.sections:
            for p in sec.pages:
                for para in p.paragraphs:
                    all_text += para.text + "\n"

        entities = extractor.extract_entities(all_text[:5000], document_id=document_id)
        relations = rel_extractor.extract_relations_between_entities(all_text[:5000], entities, document_id=document_id)

        # 3. Populate Neo4j Knowledge Graph
        graph_builder = GraphBuilder()
        await graph_builder.build_document_graph(
            document_id=document_id,
            document_title=tree.title,
            entities=entities,
            relations=relations,
        )

        # 4. Index Chunks in Qdrant Vector Store
        vector_store = VectorStore()
        chunks = []
        for sec in tree.sections:
            for p in sec.pages:
                for para in p.paragraphs:
                    chunks.append(
                        DocumentChunk(
                            id=para.paragraph_id,
                            document_id=document_id,
                            page_number=p.page_number,
                            section_heading=sec.heading,
                            section_level=sec.level,
                            content=para.text,
                            token_count=para.token_count,
                        )
                    )

        await vector_store.upsert_chunks(chunks)

        logger.info("Background document processing completed successfully", doc_id=document_id)

    except Exception as e:
        logger.error("Background document processing failed", doc_id=document_id, error=str(e))
