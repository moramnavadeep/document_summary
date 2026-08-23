-- Enable pgvector extension for dense embedding storage in PostgreSQL (optional hybrid storage)
CREATE EXTENSION IF NOT EXISTS vector;

-- Add embedding vector column to document_chunks (1024-dim for BGE-M3)
ALTER TABLE document_chunks
ADD COLUMN IF NOT EXISTS embedding vector(1024);

-- Add entity embedding vector (256-dim for graph RotatE representation)
ALTER TABLE entities
ADD COLUMN IF NOT EXISTS embedding vector(256);

-- HNSW index for high-recall vector search within Postgres if Qdrant is bypassed
CREATE INDEX IF NOT EXISTS idx_doc_chunks_embedding_hnsw
ON document_chunks USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
