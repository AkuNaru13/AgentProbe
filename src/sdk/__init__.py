"""Compatibility import for source checkouts."""


def __getattr__(name):
    if name == "TraceVouchClient":
        from .client import TraceVouchClient

        return TraceVouchClient
    raise AttributeError(name)
