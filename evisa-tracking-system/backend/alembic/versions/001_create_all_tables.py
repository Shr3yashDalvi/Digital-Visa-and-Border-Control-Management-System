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

# revision identifiers, used by Alembic.
revision: str = "001_create_all_tables"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Enum types ---
    user_role = sa.Enum("traveller", "admin", "officer", name="user_role")
    application_status = sa.Enum(
        "SUBMITTED",
        "DOCUMENTS_PENDING",
        "UNDER_REVIEW",
        "APPROVED",
        "REJECTED",
        "ACTIVE",
        "EXPIRED",
        "BLOCKED",
        name="application_status",
    )
    document_status = sa.Enum("PENDING", "VERIFIED", "REJECTED", name="document_status")
    visa_code_status = sa.Enum("ACTIVE", "EXPIRED", "BLOCKED", name="visa_code_status")
    entry_exit_type = sa.Enum("ENTRY", "EXIT", name="entry_exit_type")

    user_role.create(op.get_bind(), checkfirst=True)
    application_status.create(op.get_bind(), checkfirst=True)
    document_status.create(op.get_bind(), checkfirst=True)
    visa_code_status.create(op.get_bind(), checkfirst=True)
    entry_exit_type.create(op.get_bind(), checkfirst=True)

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

    sa.Enum(name="entry_exit_type").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="visa_code_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="document_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="application_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="user_role").drop(op.get_bind(), checkfirst=True)
