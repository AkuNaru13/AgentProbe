"""Compatibility import for source checkouts."""


def __getattr__(name):
    if name == "AgentProbeClient":
        from .client import AgentProbeClient

        return AgentProbeClient
    raise AttributeError(name)
