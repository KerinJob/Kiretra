from alembic import context
from database import make_engine

engine = context.config.attributes.get("engine") or make_engine()
with engine.connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
