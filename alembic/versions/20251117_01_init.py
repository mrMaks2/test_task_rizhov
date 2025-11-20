from alembic import op
import sqlalchemy as sa

revision = '20251117_01_init'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Создание типа для продукта с проверкой на существование
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'product_type') THEN
            CREATE TYPE product_type AS ENUM ('consumable', 'permanent');
        END IF;
    END $$;
    """)

    # Создание таблицы пользователей
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=50), nullable=False, unique=True),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("balance", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_users_username", "users", ["username"])
    op.create_index("ix_users_email", "users", ["email"])

    # Создание таблицы продуктов - используем текстовый тип вместо ENUM
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("type", sa.String(length=20), nullable=False),  # Используем String, а не ENUM
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )
    op.create_index("ix_products_name", "products", ["name"])

    # Создание типа для статуса транзакции с проверкой на существование
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tx_status') THEN
            CREATE TYPE tx_status AS ENUM ('pending', 'completed', 'failed');
        END IF;
    END $$;
    """)

    # Создание таблицы транзакций
    op.create_table(
        "transactions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id"), nullable=True),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("status", sa.Enum('pending', 'completed', 'failed', name='tx_status'), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_tx_user_id", "transactions", ["user_id"])
    op.create_index("ix_tx_product_id_created_at", "transactions", ["product_id", "created_at"])

    # Создание таблицы инвентаря
    op.create_table(
        "inventories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id", ondelete="CASCADE")),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "purchased_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("user_id", "product_id", name="uq_inventory_user_product"),
    )
    op.create_index("ix_inventory_user_id", "inventories", ["user_id"])

    # Создание таблицы idempotency_keys
    op.create_table(
        "idempotency_keys",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("operation", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("key", name="uq_idempotency_key"),
    )


def downgrade() -> None:
    # Удаление таблиц в обратном порядке их создания
    op.drop_table("idempotency_keys")
    op.drop_index("ix_inventory_user_id", table_name="inventories")
    op.drop_table("inventories")
    op.drop_index("ix_tx_product_id_created_at", table_name="transactions")
    op.drop_index("ix_tx_user_id", table_name="transactions")
    op.drop_table("transactions")
    op.drop_table("products")
    op.drop_table("users")

    # Удаление типов с проверкой на существование
    op.execute("DROP TYPE IF EXISTS tx_status")
    op.execute("DROP TYPE IF EXISTS product_type")
