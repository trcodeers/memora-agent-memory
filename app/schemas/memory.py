from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class MemoryCreate(BaseModel):
    content: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


class MemoryUpdate(BaseModel):
    content: str | None = Field(default=None, min_length=1)
    metadata: dict[str, Any] | None = None

    @model_validator(mode="after")
    def reject_null_updates(self) -> "MemoryUpdate":
        if "content" in self.model_fields_set and self.content is None:
            raise ValueError("content cannot be null")
        if "metadata" in self.model_fields_set and self.metadata is None:
            raise ValueError("metadata cannot be null")
        return self


class MemoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    content: str
    metadata: dict[str, Any] = Field(
        validation_alias="memory_metadata",
        serialization_alias="metadata",
    )
    created_at: datetime
    updated_at: datetime
