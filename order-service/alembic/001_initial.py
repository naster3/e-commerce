"""
Initial migration - Create orders, order_items, outbox_events, and idempotency_keys tables

Revision ID: 001_initial
Create Date: 2025-10-26

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create orders table
    op.create_table(
        'orders',
        sa.Column('id', sa.String(50), primary_key=True),
        sa.Column('status', sa.String(50), nullable=False),
        sa.Column('customer_email', sa.String(255), nullable=False),
        sa.Column('customer_name', sa.String(255), nullable=False),
        sa.Column('shipping_address', sa.Text(), nullable=False),
        sa.Column('billing_address', sa.Text(), nullable=False),
        sa.Column('payment_method', sa.String(100), nullable=False),
        sa.Column('currency', sa.String(3), nullable=False, server_default='USD'),
        sa.Column('total', sa.Numeric(10, 2), nullable=False),
        sa.Column('tracking_number', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()'))
    )
    
    # Indexes for orders
    op.create_index('idx_orders_status', 'orders', ['status'])
    op.create_index('idx_orders_customer_email', 'orders', ['customer_email'])
    op.create_index('idx_orders_created_at', 'orders', ['created_at'])
    op.create_index('idx_status_created', 'orders', ['status', 'created_at'])
    op.create_index('idx_customer_created', 'orders', ['customer_email', 'created_at'])
    
    # Create order_items table
    op.create_table(
        'order_items',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('order_id', sa.String(50), sa.ForeignKey('orders.id'), nullable=False),
        sa.Column('sku', sa.String(100), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('unit_price', sa.Numeric(10, 2), nullable=False),
        sa.Column('subtotal', sa.Numeric(10, 2), nullable=False)
    )
    
    # Index for order_items
    op.create_index('idx_order_items_order_id', 'order_items', ['order_id'])
    
    # Create outbox_events table
    op.create_table(
        'outbox_events',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('event_id', sa.String(50), unique=True, nullable=False),
        sa.Column('event_type', sa.String(100), nullable=False),
        sa.Column('aggregate_id', sa.String(50), nullable=False),
        sa.Column('payload', sa.Text(), nullable=False),
        sa.Column('occurred_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('processed_at', sa.DateTime(), nullable=True)
    )
    
    # Indexes for outbox_events
    op.create_index('idx_outbox_event_id', 'outbox_events', ['event_id'])
    op.create_index('idx_outbox_aggregate_id', 'outbox_events', ['aggregate_id'])
    op.create_index('idx_processed_occurred', 'outbox_events', ['processed_at', 'occurred_at'])
    
    # Create idempotency_keys table
    op.create_table(
        'idempotency_keys',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('idempotency_key', sa.String(255), unique=True, nullable=False),
        sa.Column('request_method', sa.String(10), nullable=False),
        sa.Column('request_path', sa.String(500), nullable=False),
        sa.Column('response_status', sa.Integer(), nullable=False),
        sa.Column('response_body', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()'))
    )
    
    # Indexes for idempotency_keys
    op.create_index('idx_idempotency_key', 'idempotency_keys', ['idempotency_key'])
    op.create_index('idx_idempotency_created', 'idempotency_keys', ['created_at'])


def downgrade():
    op.drop_table('idempotency_keys')
    op.drop_table('outbox_events')
    op.drop_table('order_items')
    op.drop_table('orders')