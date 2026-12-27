"""**Beta.** Client for Nuvei's REST 2.0 API, which Nuvei also labels Beta. It can change in a minor release.

Request and response types are in ``nuvei.v2.types``, one module per API.
"""

from __future__ import annotations

from .client import AsyncNuveiV2, NuveiV2, is_approved

__all__ = ["AsyncNuveiV2", "NuveiV2", "is_approved"]
