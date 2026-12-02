
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.models.repository_target import RepositoryTargetRecord
from backend.app.targets.models import RepositoryTarget
from backend.app.targets.store import TargetAlreadyExistsError


class PostgresTargetStore:
    """PostgreSQL-backed repository target store."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, target: RepositoryTarget) -> None:
        record = RepositoryTargetRecord(
            id=target.id,
            provider=target.provider.value,
            url=target.url,
            default_branch=target.default_branch,
        )

        self.db.add(record)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()

            if self.db.get(RepositoryTargetRecord, target.id) is not None:
                raise TargetAlreadyExistsError(target.id) from None

            raise

    def get(self, target_id: str) -> RepositoryTarget | None:
        record = self.db.get(RepositoryTargetRecord, target_id)

        if record is None:
            return None

        return self._to_domain(record)

    def list(self) -> list[RepositoryTarget]:
        statement = select(RepositoryTargetRecord).order_by(
            RepositoryTargetRecord.id
        )
        records = self.db.scalars(statement).all()

        return [self._to_domain(record) for record in records]

    @staticmethod
    def _to_domain(record: RepositoryTargetRecord) -> RepositoryTarget:
        return RepositoryTarget(
            id=record.id,
            provider=record.provider,
            url=record.url,
            default_branch=record.default_branch,
        )
