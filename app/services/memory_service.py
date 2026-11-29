from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memory import Memory
from app.schemas.memory import MemoryCreate, MemoryRead, MemoryUpdate


def create_memory(db: Session, payload: MemoryCreate) -> MemoryRead:
    memory = Memory(
        content=payload.content,
        memory_metadata=payload.metadata,
    )
    db.add(memory)
    db.commit()
    db.refresh(memory)
    return MemoryRead.model_validate(memory)


def list_memories(
    db: Session,
    *,
    q: str | None,
    limit: int,
    offset: int,
) -> list[MemoryRead]:
    statement = select(Memory).order_by(Memory.created_at.desc())
    if q:
        statement = statement.where(Memory.content.ilike(f"%{q}%"))
    memories = db.scalars(statement.limit(limit).offset(offset)).all()
    return [MemoryRead.model_validate(memory) for memory in memories]


def get_memory(db: Session, memory_id: str) -> MemoryRead | None:
    memory = db.get(Memory, memory_id)
    return MemoryRead.model_validate(memory) if memory is not None else None


def update_memory(
    db: Session,
    memory_id: str,
    payload: MemoryUpdate,
) -> MemoryRead | None:
    memory = db.get(Memory, memory_id)
    if memory is None:
        return None

    updates = payload.model_dump(exclude_unset=True)
    if "content" in updates:
        memory.content = updates["content"]
    if "metadata" in updates:
        memory.memory_metadata = updates["metadata"]
    db.commit()
    db.refresh(memory)
    return MemoryRead.model_validate(memory)


def delete_memory(db: Session, memory_id: str) -> bool:
    memory = db.get(Memory, memory_id)
    if memory is None:
        return False
    db.delete(memory)
    db.commit()
    return True
