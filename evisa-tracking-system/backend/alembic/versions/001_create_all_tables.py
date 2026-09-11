"""create all tables

Revision ID: 001_create_all_tables
Revises:
Create Date: 2026-07-07 10:30:00.000000

Creates all 6 core tables for the e-visa tracking system:
- users
- visa_applications
- documents
- visa_codes
- entry_exit_records
- notifications
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "001_create_all_tables"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _create_enum_if_not_exists(type_name: str, values_sql: str) -> None:
    """
    Create a PostgreSQL ENUM only if it does not already exist.

    Safe for redeploys / partial failed migrations where the type
    was created but Alembic did not finish recording the revision.
    """
    op.execute(
        f"""
DO $$ BEGIN
    CREATE TYPE {type_name} AS ENUM ({values_sql});
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;
"""
    )


def upgrade() -> None:
    # --- Enum types (idempotent) ---
    _create_enum_if_not_exists(
        "user_role",
        "'traveller', 'admin', 'officer'",
    )
    _create_enum_if_not_exists(
        "application_status",
        "'SUBMITTED', 'DOCUMENTS_PENDING', 'UNDER_REVIEW', 'APPROVED', "
        "'REJECTED', 'ACTIVE', 'EXPIRED', 'BLOCKED'",
    )
    _create_enum_if_not_exists(
        "document_status",
        "'PENDING', 'VERIFIED', 'REJECTED'",
    )
    _create_enum_if_not_exists(
        "visa_code_status",
        "'ACTIVE', 'EXPIRED', 'BLOCKED'",
    )
    _create_enum_if_not_exists(
        "entry_exit_type",
        "'ENTRY', 'EXIT'",
    )

    # create_type=False → SQLAlchemy will NOT emit CREATE TYPE again
    # when create_table runs (that was causing DuplicateObject on Render).
    user_role = postgresql.ENUM(
        "traveller",
        "admin",
        "officer",
        name="user_role",
        create_type=False,
    )
    application_status = postgresql.ENUM(
        "SUBMITTED",
        "DOCUMENTS_PENDING",
        "UNDER_REVIEW",
        "APPROVED",
        "REJECTED",
        "ACTIVE",
        "EXPIRED",
        "BLOCKED",
        name="application_status",
        create_type=False,
    )
    document_status = postgresql.ENUM(
        "PENDING",
        "VERIFIED",
        "REJECTED",
        name="document_status",
        create_type=False,
    )
    visa_code_status = postgresql.ENUM(
        "ACTIVE",
        "EXPIRED",
        "BLOCKED",
        name="visa_code_status",
        create_type=False,
    )
    entry_exit_type = postgresql.ENUM(
        "ENTRY",
        "EXIT",
        name="entry_exit_type",
        create_type=False,
    )

    # --- 1. users ---
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("passport_number", sa.String(length=50), nullable=True),
        sa.Column("nationality", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)

    # --- 2. visa_applications ---
    op.create_table(
        "visa_applications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("visa_type", sa.String(length=50), nullable=False),
        sa.Column("travel_purpose", sa.Text(), nullable=False),
        sa.Column("travel_start_date", sa.Date(), nullable=False),
        sa.Column("travel_end_date", sa.Date(), nullable=False),
        sa.Column("application_status", application_status, nullable=False),
        sa.Column("issue_date", sa.Date(), nullable=True),
        sa.Column("expiry_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_visa_applications_id"), "visa_applications", ["id"], unique=False)
    op.create_index(
        op.f("ix_visa_applications_user_id"),
        "visa_applications",
        ["user_id"],
        unique=False,
    )

    # --- 3. documents ---
    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("document_type", sa.String(length=50), nullable=False),
        sa.Column("file_url", sa.String(length=500), nullable=False),
        sa.Column("status", document_status, nullable=False),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("uploaded_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["visa_applications.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_documents_application_id"), "documents", ["application_id"], unique=False)
    op.create_index(op.f("ix_documents_id"), "documents", ["id"], unique=False)

    # --- 4. visa_codes ---
    op.create_table(
        "visa_codes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=6), nullable=False),
        sa.Column("qr_code_url", sa.String(length=500), nullable=False),
        sa.Column("status", visa_code_status, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["application_id"], ["visa_applications.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("application_id"),
    )
    op.create_index(op.f("ix_visa_codes_application_id"), "visa_codes", ["application_id"], unique=True)
    op.create_index(op.f("ix_visa_codes_code"), "visa_codes", ["code"], unique=True)
    op.create_index(op.f("ix_visa_codes_id"), "visa_codes", ["id"], unique=False)

    # --- 5. entry_exit_records ---
    op.create_table(
        "entry_exit_records",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("visa_code_id", sa.Integer(), nullable=False),
        sa.Column("type", entry_exit_type, nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("airport", sa.String(length=150), nullable=False),
        sa.Column("recorded_by_officer_id", sa.Integer(), nullable=False),
        sa.Column("recorded_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["recorded_by_officer_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["visa_code_id"], ["visa_codes.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_entry_exit_records_id"), "entry_exit_records", ["id"], unique=False)
    op.create_index(
        op.f("ix_entry_exit_records_recorded_by_officer_id"),
        "entry_exit_records",
        ["recorded_by_officer_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_entry_exit_records_user_id"),
        "entry_exit_records",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_entry_exit_records_visa_code_id"),
        "entry_exit_records",
        ["visa_code_id"],
        unique=False,
    )

    # --- 6. notifications ---
    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_notifications_id"), "notifications", ["id"], unique=False)
    op.create_index(op.f("ix_notifications_user_id"), "notifications", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_notifications_user_id"), table_name="notifications")
    op.drop_index(op.f("ix_notifications_id"), table_name="notifications")
    op.drop_table("notifications")

    op.drop_index(op.f("ix_entry_exit_records_visa_code_id"), table_name="entry_exit_records")
    op.drop_index(op.f("ix_entry_exit_records_user_id"), table_name="entry_exit_records")
    op.drop_index(
        op.f("ix_entry_exit_records_recorded_by_officer_id"),
        table_name="entry_exit_records",
    )
    op.drop_index(op.f("ix_entry_exit_records_id"), table_name="entry_exit_records")
    op.drop_table("entry_exit_records")

    op.drop_index(op.f("ix_visa_codes_id"), table_name="visa_codes")
    op.drop_index(op.f("ix_visa_codes_code"), table_name="visa_codes")
    op.drop_index(op.f("ix_visa_codes_application_id"), table_name="visa_codes")
    op.drop_table("visa_codes")

    op.drop_index(op.f("ix_documents_id"), table_name="documents")
    op.drop_index(op.f("ix_documents_application_id"), table_name="documents")
    op.drop_table("documents")

    op.drop_index(op.f("ix_visa_applications_user_id"), table_name="visa_applications")
    op.drop_index(op.f("ix_visa_applications_id"), table_name="visa_applications")
    op.drop_table("visa_applications")

    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    # Safe drops if types were left behind by a partial migration
    op.execute("DROP TYPE IF EXISTS entry_exit_type")
    op.execute("DROP TYPE IF EXISTS visa_code_status")
    op.execute("DROP TYPE IF EXISTS document_status")
    op.execute("DROP TYPE IF EXISTS application_status")
    op.execute("DROP TYPE IF EXISTS user_role")
