"""
DocMind Domain Ontology Definitions.
Defines domain hierarchies (Scientific, Legal, Financial, Medical, Technical) and relation constraints.
"""

from enum import Enum
from typing import Dict, List, Set
from pydantic import BaseModel


class DocumentDomain(str, Enum):
    SCIENTIFIC = "scientific"
    TECHNICAL = "technical"
    LEGAL = "legal"
    FINANCIAL = "financial"
    MEDICAL = "medical"
    GENERAL = "general"


class RelationSchema(BaseModel):
    allowed_sources: List[str]
    allowed_targets: List[str]
    description: str


class DocMindOntology:
    DOMAIN_ENTITIES: Dict[DocumentDomain, List[str]] = {
        DocumentDomain.SCIENTIFIC: ["Method", "Dataset", "Metric", "Hypothesis", "Experiment", "Author", "Venue"],
        DocumentDomain.TECHNICAL: ["Architecture", "Module", "API", "Protocol", "Hardware", "PerformanceMetric"],
        DocumentDomain.LEGAL: ["Party", "Obligation", "Clause", "Jurisdiction", "Statute", "Precedent"],
        DocumentDomain.FINANCIAL: ["Ticker", "Company", "Revenue", "EBITDA", "Quarter", "RiskFactor"],
        DocumentDomain.MEDICAL: ["Drug", "Dosage", "Disease", "PatientCohort", "ClinicalTrial"],
        DocumentDomain.GENERAL: ["Person", "Organization", "Location", "Date", "Event", "Concept"],
    }

    RELATION_SCHEMAS: Dict[str, RelationSchema] = {
        "improves_upon": RelationSchema(
            allowed_sources=["Method", "Architecture", "Technology"],
            allowed_targets=["Method", "Architecture", "Technology"],
            description="Indicates an engineering or scientific advancement over an existing baseline.",
        ),
        "evaluated_on": RelationSchema(
            allowed_sources=["Method", "Architecture"],
            allowed_targets=["Dataset", "Benchmark", "PatientCohort"],
            description="Links an algorithm to the dataset or benchmark on which its performance was measured.",
        ),
        "achieves": RelationSchema(
            allowed_sources=["Method", "Architecture"],
            allowed_targets=["Metric", "Revenue", "PerformanceMetric"],
            description="Quantifiable performance, accuracy, or financial outcome.",
        ),
    }

    @classmethod
    def get_entity_types_for_domain(cls, domain: DocumentDomain) -> List[str]:
        return cls.DOMAIN_ENTITIES.get(domain, cls.DOMAIN_ENTITIES[DocumentDomain.GENERAL])
