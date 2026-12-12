
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify


class SQLValidator:

    # -----------------------------------------
    # 1. Security validation
    # -----------------------------------------
    def validate_sql(self, query):

        try:
            statements = sqlglot.parse(
                query,
                read="mysql"
            )

            # Reject empty or multiple statements
            if len(statements) != 1:
                return False

            statement = statements[0]

            if statement is None:
                return False

            # Allow only SELECT queries
            if not isinstance(statement, exp.Query):
                return False

            # Reject SELECT INTO
            if statement.find(exp.Into):
                return False

            # Reject locking queries
            if statement.find(exp.Lock):
                return False

            # Reject dangerous functions
            dangerous_functions = [
                "SLEEP",
                "BENCHMARK",
                "LOAD_FILE"
            ]

            for func in statement.find_all(exp.Func):

                if func.sql_name().upper() in dangerous_functions:
                    return False

            return True

        except Exception:
            return False

    # -----------------------------------------
    # 2. Database schema validation
    # -----------------------------------------
    def validate_schema(self, query, database_schema):

        try:

            # Convert database schema into SQLGlot format
            schema = {}

            for table, columns in database_schema.items():

                schema[table] = {
                    column["column"]: column["data_type"]
                    for column in columns
                }

            # Parse SQL
            statements = sqlglot.parse(
                query,
                read="mysql"
            )

            if len(statements) != 1 or statements[0] is None:
                return False, "Invalid SQL query."

            statement = statements[0]

            # Validate tables and columns
            qualify(
                statement,
                dialect="mysql",
                schema=schema,
                validate_qualify_columns=True
            )

            return True, "SQL schema validation successful."

        except Exception as e:

            error = str(e)

            if "Table" in error:
                message = (
                    "Table not found in your database. "
                    "Please check the table name."
                )

            elif "Column" in error:
                message = (
                    "Column not found in your database. "
                    "Please check the column name."
                )

            else:
                message = (
                    "SQL validation failed. "
                    "Please check your tables and columns."
                )

            return False, message

    # -----------------------------------------
    # 3. Combined validation
    # -----------------------------------------
    def validate_query(self, query, database_schema):

        # First check security
        if not self.validate_sql(query):
            return False, "SQL query failed security validation."

        # Then check database schema
        is_valid, message = self.validate_schema(
            query,
            database_schema
        )

        if not is_valid:
            return False, message

        return True, "SQL query is valid."
