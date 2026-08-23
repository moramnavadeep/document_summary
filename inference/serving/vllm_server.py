"""
vLLM High-Throughput Serving Server for DocMind models.
Wraps vLLM with OpenAI-compatible API serving and DocMind special token handling.
"""

import argparse
import subprocess
from pathlib import Path
import structlog

logger = structlog.get_logger(__name__)


def launch_vllm_server(
    model_path: str,
    port: int = 8001,
    gpu_memory_utilization: float = 0.85,
    max_model_len: int = 131072,
):
    logger.info("Launching vLLM OpenAI-compatible server", model=model_path, port=port)
    cmd = [
        "python",
        "-m",
        "vllm.entrypoints.openai.api_server",
        "--model",
        model_path,
        "--port",
        str(port),
        "--gpu-memory-utilization",
        str(gpu_memory_utilization),
        "--max-model-len",
        str(max_model_len),
        "--trust-remote-code",
    ]
    logger.info("Command ready", cmd=" ".join(cmd))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DocMind vLLM Server")
    parser.add_argument("--model", type=str, default="Qwen/Qwen2.5-7B-Instruct")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    launch_vllm_server(args.model, args.port)
