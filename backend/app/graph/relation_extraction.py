"""Typed relationship edges for the partner graph."""

from dataclasses import dataclass
from typing import Literal

RelationType = Literal[
    "supplier", "customer", "distributor", "platform",
    "licensing", "joint_venture", "research_partner",
    "investor", "dependency", "competitor",
]

RELATION_COLORS = {
    "supplier": "#10B981",
    "customer": "#3B82F6",
    "distributor": "#F59E0B",
    "platform": "#8B5CF6",
    "licensing": "#EC4899",
    "joint_venture": "#06B6D4",
    "research_partner": "#14B8A6",
    "investor": "#F97316",
    "dependency": "#EF4444",
    "competitor": "#6B7280",
}


@dataclass
class RelationshipEdge:
    src_company_id: str
    dst_company_id: str
    relation_type: RelationType
    confidence: float
    evidence_doc_id: str
    evidence_text: str
    recency_weight: float
    materiality_weight: float


def composite_weight(edge: RelationshipEdge) -> float:
    return edge.confidence * edge.recency_weight * edge.materiality_weight
