import mysql.connector
import os
import certifi
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():

    host = os.getenv("DB_HOST", "localhost")

    config = {
        "host": host,
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "database": os.getenv("DB_NAME")
    }

    # Secure connection for TiDB Cloud
    if host not in ("localhost", "127.0.0.1"):

        config.update({
            "ssl_ca": certifi.where(),
            "ssl_verify_cert": True,
            "ssl_verify_identity": True
        })

    return mysql.connector.connect(**config)