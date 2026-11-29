from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.memory import MemoryCreate, MemoryRead, MemoryUpdate
from app.services import memory_service

router = APIRouter(prefix="/memories", tags=["memories"])
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post(
    "",
    response_model=MemoryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_memory(payload: MemoryCreate, db: DatabaseSession) -> MemoryRead:
    return memory_service.create_memory(db, payload)


@router.get("", response_model=list[MemoryRead])
def list_memories(
    db: DatabaseSession,
    q: Annotated[str | None, Query(description="Search memory content")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[MemoryRead]:
    return memory_service.list_memories(db, q=q, limit=limit, offset=offset)


@router.get("/{memory_id}", response_model=MemoryRead)
def get_memory(memory_id: str, db: DatabaseSession) -> MemoryRead:
    memory = memory_service.get_memory(db, memory_id)
    if memory is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found",
        )
    return memory


@router.patch("/{memory_id}", response_model=MemoryRead)
def update_memory(
    memory_id: str,
    payload: MemoryUpdate,
    db: DatabaseSession,
) -> MemoryRead:
    memory = memory_service.update_memory(db, memory_id, payload)
    if memory is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found",
        )
    return memory


@router.delete("/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(memory_id: str, db: DatabaseSession) -> Response:
    if not memory_service.delete_memory(db, memory_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
