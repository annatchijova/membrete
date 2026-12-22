from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Completion:
    text: str
    model: str
    metadata: dict


class Adapter(Protocol):
    name: str

    def complete(self, *, system: str, prompt: str, model: str) -> Completion: ...
