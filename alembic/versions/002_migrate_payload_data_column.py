import sqlalchemy as sa
from alembic import op

revision = "002_migrate_payload_data_column"
down_revision = "001_create_payments_and_outbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    result = bind.execute(
        sa.text(
            "SELECT 1 FROM information_schema.columns WHERE table_name = 'payments' AND column_name = 'payload_data'"
        )
    )
    if result.fetchone() is None:
        op.add_column("payments", sa.Column("payload_data", sa.JSON(), nullable=True))
        op.execute("UPDATE payments SET payload_data = COALESCE(metadata, '{}'::json)")
        op.alter_column("payments", "payload_data", nullable=False, server_default="{}")
        op.drop_column("payments", "metadata")


def downgrade() -> None:
    bind = op.get_bind()
    result = bind.execute(
        sa.text(
            "SELECT 1 FROM information_schema.columns WHERE table_name = 'payments' AND column_name = 'metadata'"
        )
    )
    if result.fetchone() is None:
        op.add_column("payments", sa.Column("metadata", sa.JSON(), nullable=True))
        op.execute("UPDATE payments SET metadata = payload_data")
        op.alter_column("payments", "metadata", nullable=False, server_default="{}")
        op.drop_column("payments", "payload_data")
