
import os
import mysql.connector
from dotenv import load_dotenv
import pandas as pd


class DbHelper:

    def __init__(self):

        load_dotenv()

        self.conn = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        print("Database connected successfully!")

    def get_connection(self):
        return self.conn

    # Retrieve actual database schema
    def get_database_schema(self):

        cursor = self.conn.cursor()

        try:
            cursor.execute("""
                SELECT
                    TABLE_NAME,
                    COLUMN_NAME,
                    DATA_TYPE,
                    COLUMN_KEY
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = %s
                ORDER BY TABLE_NAME, ORDINAL_POSITION
            """, (os.getenv("DB_NAME"),))

            rows = cursor.fetchall()

            schema = {}

            for table, column, data_type, key in rows:

                if table not in schema:
                    schema[table] = []

                schema[table].append({
                    "column": column,
                    "data_type": data_type,
                    "key": key
                })

            return schema

        finally:
            cursor.close()

    # Convert schema into readable text for Gemini
    def get_schema_as_text(self):

        schema = self.get_database_schema()

        schema_text = ""

        for table, columns in schema.items():

            schema_text += f"\nTable: {table}\n"

            for column in columns:

                schema_text += (
                    f"  {column['column']} "
                    f"({column['data_type']}) "
                    f"{column['key']}\n"
                )

        return schema_text

    # Execute SELECT query
    def execute_query(self, query):

        cursor = self.conn.cursor()

        try:
            cursor.execute(query)

            rows = cursor.fetchall()

            columns = [
                description[0]
                for description in cursor.description
            ]

            return pd.DataFrame(rows, columns=columns)

        finally:
            cursor.close()

    def close_connection(self):

        if self.conn.is_connected():
            self.conn.close()
