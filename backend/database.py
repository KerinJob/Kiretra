from sqlalchemy import URL, create_engine
from local_db import APP_PASSWORD, PORT


def make_engine():
    url = URL.create("postgresql+psycopg", username="kiretra",
                     password=APP_PASSWORD.read_text().strip(),
                     host="127.0.0.1", port=PORT, database="kiretra")
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
