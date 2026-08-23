# DocMind: Enterprise Document Intelligence & Knowledge Platform

DocMind is a commercial-grade, document-native AI platform designed for end-to-end understanding, graph-augmented reasoning, and evidence-grounded generation over complex document repositories (PDFs, research papers, legal filings, financial reports, technical manuals).

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                       AI DOCUMENT WORKSPACE (Next.js)                   │
│   Upload • Search • Interactive Chat • Synthesize • Graph • Compare     │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        DOCMIND BACKEND & ORCHESTRATOR                   │
│    FastAPI • Celery Async Workers • Hybrid Retrieval • GraphRAG Engine  │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    DOCMIND PROPRIETARY AI CORE (LLM)                    │
│   Hierarchical Landmark Memory (HLM) • Graph Conditioning (GC)          │
│   Evidence-Aware Decoder (EAD) • Multimodal Vision / Table Fusion       │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         KNOWLEDGE & STORAGE OS                          │
│   PostgreSQL • Qdrant Vector Store • Neo4j Graph DB • Redis • MinIO     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Key Features

1. **Document Understanding Engine**:
   - Layout-aware parsing, scanned PDF OCR (PaddleOCR), boundary segmentation, table extraction (markdown/matrix), figure extraction, and mathematical equation parsing.
   - 4-tier structural representation: Document → Section → Page → Paragraph (`DocumentMemoryTree`).

2. **Knowledge & Graph Engine (GraphRAG)**:
   - Zero-shot / Few-shot Named Entity Recognition (GLiNER) & Relation Extraction (REBEL).
   - Knowledge Graph construction with Neo4j.
   - Multi-hop path reasoning, contradiction detection, and hybrid dense/sparse retrieval (BM25 + BGE-M3 + RRF).

3. **Proprietary DocMind Model Architecture**:
   - **Hierarchical Landmark Memory (HLM)**: Decomposed multi-tier attention enabling scalable 128k+ long-context processing without quadratic overhead.
   - **Graph Conditioning (GC)**: Relative Random Walk Probabilities (RRWP) attention bias, cross-attention graph adapters, and entity gating.
   - **Evidence-Aware Decoder (EAD)**: Low-rank pointer network dynamically grounding claims to exact document source spans (page, paragraph, bounding box).
   - **DocMind Vision**: Dynamic high-resolution ViT token compression + H-Reducer table preservation.

4. **Production AI Workspace**:
   - Modern Next.js 14 application with responsive document viewer, streaming chat, interactive graph exploration, citation sidebar, and multi-document comparison.

---

## Model Family

| Model | Base Size | Target Use Case | Serving Memory |
| :--- | :--- | :--- | :--- |
| **DocMind-S** | 3B | High-throughput, edge, filtering | ~4 GB VRAM (Q4) |
| **DocMind-M** | 7B | **Primary Production Workhorse** | ~8 GB VRAM (Q4) / 16 GB (FP16) |
| **DocMind-L** | 14B | Deep reasoning, scientific papers | ~14 GB VRAM (Q4) / 32 GB (FP16) |
| **DocMind-Research** | 14B | Specialized for scientific synthesis & discovery | ~14 GB VRAM (Q4) |
| **DocMind-Vision** | 7B + 400M ViT | Scanned records, complex tables & charts | ~10 GB VRAM (Q4) |

---

## Quickstart

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ & pnpm
- Python 3.11+ & uv

### 1. Launch Infrastructure
```bash
make docker-up
```
This spins up PostgreSQL (5432), Redis (6379), Qdrant (6333), Neo4j (7474/7687), MinIO (9000/9001), MLflow (5000), Prometheus (9090), and Grafana (3001).

### 2. Install Dependencies & Setup Environment
```bash
make setup
make migrate
```

### 3. Run Development Services
```bash
make dev
```
- Web UI: `http://localhost:3000`
- API Gateway & Docs: `http://localhost:8000/docs`
- Inference Server: `http://localhost:8001/v1/models`

---

## Repository Structure

```text
docmind/
├── apps/
│   ├── api/                 # FastAPI gateway, routes, background jobs
│   └── web/                 # Next.js 14 modern frontend workspace
├── ai/
│   ├── docmind/             # Model architectures (HLM, GC, EAD, Multimodal)
│   ├── training/            # Continued pretraining, SFT, DPO, distillation
│   ├── datasets/            # Parsing, tokenization, filtering pipelines
│   └── evaluation/          # Benchmarking (QASPER, GovReport, FActScore, DocVQA)
├── document-engine/         # PDF, OCR, Layout, Tables, Equations, Hierarchy
├── knowledge-engine/        # Graph builder, GraphRAG, Vector store, Evidence mapping
├── inference/               # Model routing, semantic caching, vLLM serving
└── infrastructure/          # Dockerfiles, migrations, database configs, monitoring
```

---

## License

Apache License 2.0. See [LICENSE](LICENSE) for details.
