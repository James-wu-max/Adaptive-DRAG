from types import SimpleNamespace

from model.usage_tracking_generator import UsageTrackingOpenaiGenerator


def test_usage_tracking_preserves_provider_counts_and_latency():
    generator = UsageTrackingOpenaiGenerator.__new__(UsageTrackingOpenaiGenerator)
    generator.usage_events = []
    response = SimpleNamespace(
        usage=SimpleNamespace(
            prompt_tokens=120,
            completion_tokens=30,
            total_tokens=150,
        )
    )

    generator._record_usage(response, 1.25)
    generator._record_usage(response, 0.75)

    assert generator.usage_summary() == {
        "successful_calls": 2,
        "prompt_tokens": 240,
        "completion_tokens": 60,
        "total_tokens": 300,
        "latency_seconds": 2.0,
    }


def test_usage_tracking_handles_missing_provider_usage():
    generator = UsageTrackingOpenaiGenerator.__new__(UsageTrackingOpenaiGenerator)
    generator.usage_events = []

    generator._record_usage(SimpleNamespace(usage=None), 0.5)

    assert generator.usage_summary()["total_tokens"] == 0
    assert generator.usage_summary()["successful_calls"] == 1
