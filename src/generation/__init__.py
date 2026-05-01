"""Generation modules for answer synthesis."""

from .generator import Generator
from .hallucination import HallucinationGuard

__all__ = ["Generator", "HallucinationGuard"]
