"""merge migration heads

Revision ID: 647dd6a88460
Revises: 3d547f30c202, cdd2937a4c35
Create Date: 2026-12-04 20:05:03.415655

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '647dd6a88460'
down_revision: Union[str, Sequence[str], None] = ('3d547f30c202', 'cdd2937a4c35')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
