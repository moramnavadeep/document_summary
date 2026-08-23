"""
Model Router Module.
Dynamically routes inference requests to the optimal DocMind variant based on task, token count, user plan, and latency budget.
"""

from typing import List, Dict, Any, Optional
import structlog

logger = structlog.get_logger(__name__)


class ModelRouter:
    def __init__(self):
        self.supported_models = [
            "docmind-s",
            "docmind-m",
            "docmind-l",
            "docmind-research",
            "docmind-vision",
        ]

    def route_request(
        self,
        task: str,
        token_count: int = 0,
        user_tier: str = "pro",
        has_images: bool = False,
        requested_model: Optional[str] = None,
    ) -> str:
        # If user explicitly requested a valid model, honor it if permitted by tier
        if requested_model and requested_model in self.supported_models:
            if user_tier == "free" and requested_model in ["docmind-l", "docmind-research"]:
                logger.info("Downgrading model due to free tier limits", requested=requested_model)
                return "docmind-s"
            return requested_model

        if has_images:
            return "docmind-vision"

        if task.lower() in ["research", "scientific_synthesis", "deep_analysis"]:
            return "docmind-research" if user_tier != "free" else "docmind-s"

        if token_count > 50_000 and user_tier in ["pro", "enterprise"]:
            return "docmind-l"
        elif token_count > 10_000:
            return "docmind-m"
        else:
            return "docmind-s"
