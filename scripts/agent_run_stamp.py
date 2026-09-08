"""UTC ISO-8601 stamp helper for agent run logs."""

from datetime import datetime, timezone


def run_stamp() -> str:
    """Return a UTC ISO-8601 timestamp like 2026-09-08T17:00:00Z."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    print(run_stamp())
