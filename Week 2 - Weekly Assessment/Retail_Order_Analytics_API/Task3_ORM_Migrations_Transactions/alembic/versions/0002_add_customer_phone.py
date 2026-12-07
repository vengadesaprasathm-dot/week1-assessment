"""Add phone to customers."""
from alembic import op
import sqlalchemy as sa

revision = "0002_add_customer_phone"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("orm_customers", sa.Column("phone", sa.String(30), nullable=True))


def downgrade():
    op.drop_column("orm_customers", "phone")
