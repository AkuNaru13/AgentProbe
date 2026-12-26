# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AkuNaru13

"""Keep CSV helpers usable in the API image without HTTPX installed."""

__all__ = ["TraceVouchClient"]


def __getattr__(name):
    if name == "TraceVouchClient":
        from .client import TraceVouchClient

        return TraceVouchClient
    raise AttributeError(name)
