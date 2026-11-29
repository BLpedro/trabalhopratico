"""Endpoints REST para gerenciamento de membros."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, status

from taskflow.api.dependencies import get_member_service
from taskflow.schemas import MemberCreate, MemberResponse
from taskflow.services.member_service import MemberService

router = APIRouter(prefix="/api/members", tags=["members"])


@router.post("", response_model=MemberResponse, status_code=status.HTTP_201_CREATED)
def create_member(
    payload: MemberCreate,
    service: MemberService = Depends(get_member_service),
) -> MemberResponse:
    """Cadastra um novo membro da equipe."""
    member = service.register_member(
        name=payload.name,
        email=payload.email,
        role=payload.role,
    )
    return MemberResponse(**asdict(member))


@router.get("", response_model=list[MemberResponse])
def list_members(service: MemberService = Depends(get_member_service)) -> list[MemberResponse]:
    """Lista todos os membros cadastrados."""
    return [MemberResponse(**asdict(member)) for member in service.list_members()]


@router.get("/{member_id}", response_model=MemberResponse)
def get_member(
    member_id: int,
    service: MemberService = Depends(get_member_service),
) -> MemberResponse:
    """Retorna os detalhes de um membro específico."""
    member = service.get_member(member_id)
    return MemberResponse(**asdict(member))
