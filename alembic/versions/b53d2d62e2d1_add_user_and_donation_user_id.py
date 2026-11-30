"""add user and donation.user_id

Revision ID: b53d2d62e2d1
Revises: f9b355f61d53
Create Date: 2026-11-08 15:19:05.206454

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b53d2d62e2d1'
down_revision = 'f9b355f61d53'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=320), nullable=False),
        sa.Column('hashed_password', sa.String(length=1024), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_superuser', sa.Boolean(), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_user_email'), 'user', ['email'], unique=True)

    with op.batch_alter_table('donation', schema=None) as batch_op:
        batch_op.add_column(sa.Column('user_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            'fk_donation_user_id_user',
            'user',
            ['user_id'],
            ['id'],
        )


def downgrade():
    with op.batch_alter_table('donation', schema=None) as batch_op:
        batch_op.drop_constraint(
            'fk_donation_user_id_user',
            type_='foreignkey',
        )
        batch_op.drop_column('user_id')

    op.drop_index(op.f('ix_user_email'), table_name='user')
    op.drop_table('user')
