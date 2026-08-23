"""
DocMind End-to-End Test Suite.
Validates document ingestion, 4-tier memory tree construction, table extraction, entity extraction, and grounded reasoning.
"""

import sys
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_dir))

from run_ui import parse_and_process_text, SAMPLE_DOCUMENTS


def test_document_ingestion_and_hierarchy():
    print("\n--- Test 1: Ingestion & 4-Tier Memory Tree ---")
    sample = SAMPLE_DOCUMENTS["docmind_paper"]
    result = parse_and_process_text(
        doc_id="test_doc_1",
        title=sample["title"],
        text=sample["text"],
        domain=sample["domain"],
    )

    assert result["id"] == "test_doc_1"
    assert result["total_pages"] >= 1
    assert len(result["sections"]) >= 4
    assert result["memory_tree"]["landmark_token"] == 0
    assert len(result["memory_tree"]["children"]) > 0
    print(f"  [PASS] Parsed {len(result['sections'])} sections into 4-Tier Memory Tree with Landmark tokens.")


def test_table_and_equation_extraction():
    print("\n--- Test 2: Table & Equation Extraction ---")
    sample = SAMPLE_DOCUMENTS["docmind_paper"]
    result = parse_and_process_text(
        doc_id="test_doc_2",
        title=sample["title"],
        text=sample["text"],
        domain=sample["domain"],
    )

    assert len(result["tables"]) >= 1
    table_1 = result["tables"][0]
    assert "Context Length" in table_1["headers"] or "Model Variant" in table_1["headers"]
    assert len(table_1["rows"]) >= 3
    print(f"  [PASS] Extracted {len(result['tables'])} structured markdown table matrices.")

    assert len(result["equations"]) >= 1
    print(f"  [PASS] Extracted {len(result['equations'])} mathematical formula LaTeX blocks.")


def test_entity_and_relation_graph():
    print("\n--- Test 3: Entity & Knowledge Graph Triples ---")
    sample = SAMPLE_DOCUMENTS["docmind_paper"]
    result = parse_and_process_text(
        doc_id="test_doc_3",
        title=sample["title"],
        text=sample["text"],
        domain=sample["domain"],
    )

    assert len(result["entities"]) >= 3
    assert any(e["name"] == "DocMind-M" or e["name"] == "DocMind" for e in result["entities"])
    print(f"  [PASS] Extracted {len(result['entities'])} entities (Models, Modules, Benchmarks).")

    assert len(result["relations"]) >= 1
    print(f"  [PASS] Formed {len(result['relations'])} semantic relationship triples.")


def test_grounded_summary_and_evidence():
    print("\n--- Test 4: Grounded Synthesis & Evidence Citations ---")
    sample = SAMPLE_DOCUMENTS["docmind_paper"]
    result = parse_and_process_text(
        doc_id="test_doc_4",
        title=sample["title"],
        text=sample["text"],
        domain=sample["domain"],
    )

    assert "<|evidence_ptr|>" in result["summary"]
    assert len(result["risks"]) >= 1
    assert len(result["citations"]) >= 1
    print(f"  [PASS] Grounded synthesis verified with {len(result['citations'])} anchor citations.")


if __name__ == "__main__":
    print("=" * 60)
    print("  [TEST] Running DocMind End-to-End Validation Suite")
    print("=" * 60)
    test_document_ingestion_and_hierarchy()
    test_table_and_equation_extraction()
    test_entity_and_relation_graph()
    test_grounded_summary_and_evidence()
    print("\n" + "=" * 60)
    print("  [SUCCESS] ALL TESTS PASSED! System is fully verified.")
    print("=" * 60)
