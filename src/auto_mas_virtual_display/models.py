from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class VirtualDisplayCheckResultItem(BaseModel):
    stage: str
    passed: bool
    message: str


class VirtualDisplayCheckOut(BaseModel):
    code: int = 200
    status: str = "success"
    message: str = ""
    driverVersion: int | None = None
    monitors: str | None = None
    holding: str | None = None
    results: list[VirtualDisplayCheckResultItem] = Field(default_factory=list)

    @classmethod
    def model_validate(cls, obj: Any, **kwargs: Any) -> VirtualDisplayCheckOut:
        if hasattr(obj, "model_dump"):
            obj = obj.model_dump()
        return super().model_validate(obj, **kwargs)


class VirtualDisplayDetachOut(BaseModel):
    code: int = 200
    status: str = "success"
    message: str = ""
    detached: bool = False
