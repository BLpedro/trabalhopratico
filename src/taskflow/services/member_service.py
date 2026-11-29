"""Regras de negócio para gerenciamento de membros."""

from taskflow.exceptions import ConflictError, NotFoundError, ValidationError
from taskflow.models import Member
from taskflow.repositories.member_repo import MemberRepository


class MemberService:
    """Camada de serviço para validação e gestão de membros."""

    def __init__(self, member_repo: MemberRepository) -> None:
        self.member_repo = member_repo

    def register_member(self, name: str, email: str, role: str = "developer") -> Member:
        """Valida dados e registra um novo membro evitando duplicidade de e-mail."""
        normalized_name = name.strip()
        normalized_email = email.strip().lower()
        normalized_role = role.strip().lower()

        if len(normalized_name) < 2:
            raise ValidationError("Nome do membro deve ter pelo menos 2 caracteres.")
        if "@" not in normalized_email or "." not in normalized_email.split("@")[-1]:
            raise ValidationError("Endereço de e-mail inválido.")
        if self.member_repo.get_by_email(normalized_email) is not None:
            raise ConflictError(f"Já existe um membro cadastrado com o e-mail '{normalized_email}'.")

        return self.member_repo.create(
            name=normalized_name,
            email=normalized_email,
            role=normalized_role or "developer",
        )

    def get_member(self, member_id: int) -> Member:
        """Obtém um membro ou lança NotFoundError."""
        member = self.member_repo.get_by_id(member_id)
        if member is None:
            raise NotFoundError(f"Membro {member_id} não encontrado.")
        return member

    def list_members(self) -> list[Member]:
        """Lista todos os membros registrados."""
        return self.member_repo.list_all()
