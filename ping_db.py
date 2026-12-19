import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

load_dotenv(override=True)

db_connection = None
db_cursor = None

try:
    db_connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        autocommit=False,
    )

    if db_connection.is_connected():
        db_cursor = db_connection.cursor()
        db_cursor.execute("SELECT DATABASE();")
        active_db_row = db_cursor.fetchone()
        print(f"Connected successfully to database: {active_db_row[0]}")

except Error as mysql_error:
    print(f"MySQL connection failed: {mysql_error}")

finally:
    if db_cursor is not None:
        db_cursor.close()
    if db_connection is not None and db_connection.is_connected():
        db_connection.close()
        print("Connection closed cleanly.")
