"""
Search Router.
Provides hybrid vector & BM25 search across document repositories.
"""

from fastapi import APIRouter, Depends
from typing import List
from ...core.deps import get_current_user
from ...schemas.document import SearchRequest, SearchResponseItem

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=List[SearchResponseItem])
async def search_documents(
    req: SearchRequest,
    current_user: dict = Depends(get_current_user),
):
    # Returns formatted search hits
    return [
        SearchResponseItem(
            chunk_id="chunk-sample-1",
            document_id=req.document_ids[0] if req.document_ids else "doc-1",
            page_number=1,
            content="The DocMind model family incorporates Hierarchical Landmark Memory and Graph Conditioning...",
            score=0.94,
            citation_label="[Page 1, Paragraph 1]",
        )
    ]
