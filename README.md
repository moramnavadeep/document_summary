# DocMind — Intelligent Document Analysis & Knowledge Workspace

> **DocMind** is an end-to-end AI document intelligence platform designed to parse, synthesize, extract, and visualize complex technical documents, lecture notes, academic papers, and enterprise reports.

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com)
[![Status](https://img.shields.io/badge/Platform-Live-success.svg)](http://localhost:7860)

---

## 🌟 Key Features & Capabilities

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DOCMIND WORKSPACE                                 │
├───────────────────────┬─────────────────────────────────────────────────────┤
│  Document Viewport    │  Modular Intelligence Tabs                          │
│  - Outline / TOC      │  1. Summary & Breakdown (Executive Synthesis)       │
│  - Sections & Pages   │  2. Ask Questions (Grounded Conversational AI)      │
│  - PDF & Text Reader  │  3. Visual Graph (Interactive Knowledge Network)    │
│  - 1-Click Upload     │  4. Tables & Math (Structured Matrices & KaTeX)     │
└───────────────────────┴─────────────────────────────────────────────────────┘
```

### 1. 📋 Dynamic Executive Summarization
- **Intelligent Synthesis**: Avoids raw sentence clipping; dynamically generates an Executive Overview, Structured Topic Breakdown, Key Takeaways, and Identified Risks/Constraints.
- **Stop-Word Proof Extraction**: Advanced token filtering removes prepositions, salutations, and noise words.
- **One-Click Markdown Export**: Download complete structured analytical reports instantly.

### 2. 💬 Grounded Contextual Q&A
- **Multi-Turn Chat with Markdown**: Powered by `Marked.js` for clean typography, bold headings, code blocks, and structured lists.
- **Source Citations**: Every answer is grounded directly in document pages, sections, or tables (`[Section 2: Neural Architectures, Page 1]`).

### 3. 🕸️ Interactive Knowledge & Relationship Graph
- **Force-Directed Physics**: Visualizes entities (Models, Roles, Organizations, Tools, Competencies) and directional labeled relationships.
- **Interactive Controls**: Built-in Zoom In (`+`), Zoom Out (`-`), and Auto-Fit (`Fit Graph`) toolbar.
- **Node Click Inspector**: Click any node to highlight adjacent edges and review relationship triples.

### 4. 📐 Structured Matrices & Mathematical Formulations
- **Tabular Data Extraction & Synthesis**: Generates clean side-by-side comparison tables (e.g. Encoders vs Decoders, Fine-Tuning vs PEFT LoRA, 3-Tier Architecture matrices).
- **LaTeX Math Rendering**: Formulates mathematical expressions using KaTeX (e.g. Attention mechanism, Next-token probability, LoRA weight decomposition).

---

## 🏛️ System Architecture

```
                                  +-----------------------------+
                                  |   Web UI / Client Browser   |
                                  | (Tailwind + Vis.js + Marked)|
                                  +--------------+--------------+
                                                 |
                                     HTTP / REST API (7860)
                                                 |
                                  +--------------v--------------+
                                  |  DocMind FastAPI Gateway    |
                                  +--------------+--------------+
                                                 |
         +--------------------+------------------+--------------------+--------------------+
         |                    |                                       |                    |
+--------v-------+   +--------v----------+                   +--------v-------+   +--------v-------+
| Document Engine|   | Knowledge Engine  |                   |   AI / Models  |   | Storage Layer  |
| - PyMuPDF      |   | - Entity & Triples|                   | - DocMind-M    |   | - PostgreSQL   |
| - Layout Parser|   | - Graph Builder   |                   | - LoRA Adapter |   | - Qdrant Vector|
| - Table/Math   |   | - RRF Reranking   |                   | - Evidence Dec |   | - Redis Cache  |
+----------------+   +-------------------+                   +----------------+   +----------------+
```

---

## 📁 Repository Structure

```text
docmind/
├── ai/                              # DocMind AI Core Models & Training
│   ├── docmind/                     # Proprietary DocMind Transformer Architecture
│   │   ├── architecture/            # Configs (DocMind-S, M, L, Vision, Research)
│   │   ├── attention/               # Hierarchical Landmark Memory (HLM)
│   │   ├── decoder/                 # Evidence-Aware Decoder (EAD Pointer Network)
│   │   ├── graph/                   # Graph Conditioning & RRWP Adapters
│   │   ├── multimodal/              # SigLIP Vision & Table Encoders
│   │   └── tokenizer/               # DocMind Tokenizer (152K Vocab + Special Tokens)
│   └── training/                    # SFT, DPO, Continued Pretraining & Distillation
├── apps/                            # Full-Stack Web Applications
│   ├── api/                         # FastAPI Enterprise Microservice Backend
│   └── web/                         # Next.js 14 / React Frontend Client
├── document-engine/                 # Document Parsing & Layout Analysis Engine
│   ├── pdf/                         # PyMuPDF High-Density Text & Geometry Extractor
│   ├── tables/                      # Structured Table Extractor
│   ├── equations/                   # LaTeX Equation Span Detector
│   ├── hierarchy/                   # 4-Tier Memory Tree (Doc -> Section -> Page -> Para)
│   └── segmentation/                # Logical Section Segmenter
├── knowledge-engine/                # Knowledge Graph & Semantic RAG Engine
│   ├── entity-extraction/           # Filtered Named Entity Recognition
│   ├── relation-extraction/         # Semantic Triple Extractor
│   ├── graph-rag/                   # GraphRAG Neighborhood Search
│   ├── hybrid-search/               # BM25 + Dense Vector Search with RRF
│   └── vector-search/               # Qdrant Vector Storage
├── infrastructure/                  # Production Infrastructure & Deployment
│   ├── docker/                      # Multi-stage Dockerfiles (API, Worker, DocMind)
│   ├── postgres/                    # Database Migrations & pgvector schema
│   ├── qdrant/                      # Vector Collection Setup
│   └── monitoring/                  # Prometheus & Grafana Dashboards
├── run_ui.py                        # Standalone Full-Stack Workspace Server (Port 7860)
└── tests/                           # End-to-End Automated Test Suites
```

---

## 🚀 Quick Start Guide

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/moramnavadeep/document_summary.git
cd document_summary
pip install -e .
```

### 2. Launch the Web Platform
```bash
python run_ui.py
```
Open your browser at **`http://localhost:7860`**.

### 3. Run Automated Tests
```bash
pytest tests/test_end_to_end.py -v
```

---

## 🔌 REST API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | `GET` | Interactive Document Intelligence Workspace UI |
| `/api/upload` | `POST` | Upload PDF or text file for automatic parsing |
| `/api/paste` | `POST` | Paste raw text or lecture notes for instant analysis |
| `/api/doc/{doc_id}` | `GET` | Retrieve complete structured JSON representation |
| `/api/chat` | `POST` | Submit queries for grounded contextual answers with citations |

---

## 📄 License
This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.
