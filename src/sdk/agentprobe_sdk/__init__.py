"""Keep CSV helpers usable in the API image without HTTPX installed."""

__all__ = ["AgentProbeClient"]


def __getattr__(name):
    if name == "AgentProbeClient":
        from .client import AgentProbeClient

        return AgentProbeClient
    raise AttributeError(name)
