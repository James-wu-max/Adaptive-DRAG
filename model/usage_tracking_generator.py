"""OpenAI-compatible FlashRAG generator that preserves provider usage metadata."""

from __future__ import annotations

import time

from flashrag.generator.openai_generator import OpenaiGenerator


class UsageTrackingOpenaiGenerator(OpenaiGenerator):
    """Keep successful-call token and latency metadata discarded by FlashRAG."""

    def __init__(self, config):
        self.usage_events = []
        super().__init__(config)

    async def get_response(self, input, **params):
        started = time.perf_counter()
        response = await self.client.chat.completions.create(
            model=self.model_name,
            messages=input,
            **params,
        )
        self._record_usage(response, time.perf_counter() - started)
        return response.choices[0]

    def _record_usage(self, response, latency_seconds):
        usage = getattr(response, "usage", None)
        self.usage_events.append(
            {
                "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                "completion_tokens": int(
                    getattr(usage, "completion_tokens", 0) or 0
                ),
                "total_tokens": int(getattr(usage, "total_tokens", 0) or 0),
                "latency_seconds": float(latency_seconds),
            }
        )

    def reset_usage(self):
        self.usage_events = []

    def usage_summary(self):
        return {
            "successful_calls": len(self.usage_events),
            "prompt_tokens": sum(row["prompt_tokens"] for row in self.usage_events),
            "completion_tokens": sum(
                row["completion_tokens"] for row in self.usage_events
            ),
            "total_tokens": sum(row["total_tokens"] for row in self.usage_events),
            "latency_seconds": sum(
                row["latency_seconds"] for row in self.usage_events
            ),
        }
