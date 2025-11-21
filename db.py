import mysql.connector
from mysql.connector import pooling

db_config = {
    "host": "localhost",
    "user": "app_user",
    "password": "123",
    "database": "music_app",
}

pool = mysql.connector.pooling.MySQLConnectionPool(
    pool_name="mypool", pool_size=5, **db_config
)


def get_db_connection():
    return pool.get_connection()
