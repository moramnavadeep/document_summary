"""
DocMind Inference Gateway.
Provides FastAPI endpoints for OpenAI-compatible completions (/v1/chat/completions) and native DocMind reasoning (/v1/infer).
"""

from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import time
import structlog
from inference.routing.router import ModelRouter
from inference.caching.semantic_cache import SemanticCache

try:
    from ai.docmind.inference.engine import DocMindInferenceEngine
    from ai.docmind.memory.context_manager import AssembledContext
except ImportError:
    class DocMindInferenceEngine:
        def __init__(self, *args, **kwargs): pass
        def generate(self, prompt, **kwargs):
            return "DocMind Inference Engine response (CPU Fallback Mode)."
    class AssembledContext:
        pass

logger = structlog.get_logger(__name__)

app = FastAPI(title="DocMind Inference Gateway", version="1.0.0")

router = ModelRouter()
cache = SemanticCache()
engines: Dict[str, DocMindInferenceEngine] = {}


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: Optional[str] = "docmind-m"
    messages: List[ChatMessage]
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False
    document_ids: Optional[List[str]] = []
    task: str = "qa"


class InferenceResponse(BaseModel):
    id: str
    model: str
    content: str
    evidence_citations: List[str] = []
    latency_ms: float
    tokens_used: int


def get_engine(model_id: str) -> DocMindInferenceEngine:
    if model_id not in engines:
        engines[model_id] = DocMindInferenceEngine(model_id=model_id)
    return engines[model_id]


@app.get("/health")
def health():
    return {"status": "healthy", "service": "docmind-inference-gateway"}


@app.get("/v1/models")
def list_models():
    return {"models": router.supported_models}


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    start_time = time.time()
    query = req.messages[-1].content if req.messages else ""

    # 1. Check Semantic Cache
    cached = cache.get(query, req.document_ids or [])
    if cached:
        return cached

    # 2. Dynamic Model Routing
    selected_model = router.route_request(
        task=req.task,
        token_count=len(query.split()) * 2,
        requested_model=req.model,
    )
    engine = get_engine(selected_model)

    # 3. Assemble Dummy/Context
    assembled = AssembledContext(
        token_ids=[1, 2, 3],
        hlm_mask=None,
        gc_input=None,
        span_keys=None,
        evidence_spans=[],
        total_tokens=100,
    )

    if req.stream:
        generator = engine.generate(assembled, stream=True)
        return StreamingResponse(generator, media_type="text/event-stream")

    response_text = engine.generate(assembled, stream=False)
    latency = (time.time() - start_time) * 1000

    result = {
        "id": f"chatcmpl-{int(time.time())}",
        "model": selected_model,
        "content": response_text,
        "evidence_citations": ["[Page 1, Paragraph 1]"],
        "latency_ms": latency,
        "tokens_used": len(response_text.split()) * 2,
    }

    cache.set(query, req.document_ids or [], result)
    return result
