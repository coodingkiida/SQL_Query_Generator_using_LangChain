
import re

from llm_helper import LLMHelper
from db_helper import DbHelper
from sql_validator import SQLValidator


class SQLGenerator:

    def __init__(self):
        self.llm = LLMHelper()
        self.db = DbHelper()
        self.validator = SQLValidator()

    # ------------------------------------------------
    # 1. Check unsafe user requests
    # ------------------------------------------------
    def is_safe_question(self, question):

        unsafe_keywords = [
            "delete", "drop", "truncate", "update",
            "insert", "alter", "remove", "modify",
            "change", "destroy"
        ]

        for keyword in unsafe_keywords:
            if re.search(
                r"\b" + keyword + r"\b",
                question,
                re.IGNORECASE
            ):
                return False

        return True

    # ------------------------------------------------
    # 2. Check whether the question relates to database
    # ------------------------------------------------
    def validate_question(self, question, schema):

        prompt = f"""
You are a strict database question relevance checker.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

Your task is to determine whether the question can be
answered using the available database schema.

Follow these rules:

1. VALID:
   The question is related to existing tables and columns.

2. NO_RELEVANT_TABLE:
   The question requires a table that does not exist
   in the database.

3. UNRELATED:
   The question is not related to database querying.

4. AMBIGUOUS:
   The question is database-related but is too unclear
   to understand.

Important:
- Do not invent tables or columns.
- Do not generate SQL.
- Do not assume missing tables exist.
- Consider the actual schema before deciding.
- Return exactly one status on the first line.

Required response format:

STATUS: VALID
MESSAGE: Question is relevant to the database.

OR

STATUS: NO_RELEVANT_TABLE
MESSAGE: No relevant table found for this question.

OR

STATUS: UNRELATED
MESSAGE: Please ask a database-related question.

OR

STATUS: AMBIGUOUS
MESSAGE: Please provide a clearer database question.
"""

        response = self.llm.generate_response(prompt).strip()

        # Extract classification
        match = re.search(
            r"STATUS:\s*(VALID|NO_RELEVANT_TABLE|UNRELATED|AMBIGUOUS)",
            response,
            re.IGNORECASE
        )

        if not match:
            raise ValueError(
                "Unable to validate your question. "
                "Please try again."
            )

        status = match.group(1).upper()

        messages = {
            "NO_RELEVANT_TABLE":
                "No relevant table found in your database. "
                "Please check your table names.",

            "UNRELATED":
                "This question is not related to your database. "
                "Please enter a database-related question.",

            "AMBIGUOUS":
                "Your question is unclear. "
                "Please provide a more specific question."
        }

        if status != "VALID":
            raise ValueError(messages[status])

        return True

    # ------------------------------------------------
    # 3. Generate SQL
    # ------------------------------------------------
    def generate_sql(self, question):

        question = question.strip()

        if not question:
            raise ValueError(
                "Please enter a database-related question."
            )

        # Check unsafe requests
        if not self.is_safe_question(question):
            raise ValueError(
                "Modification requests are not allowed. "
                "Please ask a read-only database question."
            )

        # Retrieve database schema
        schema = self.db.get_schema_as_text()

        if not schema or not schema.strip():
            raise ValueError(
                "Database schema is empty. "
                "Please check your database connection and tables."
            )

        # Check question relevance BEFORE SQL generation
        self.validate_question(question, schema)

        # Create SQL generation prompt
        prompt = f"""
You are an expert MySQL query generator.

Convert the user's question into a valid MySQL SELECT query.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

STRICT RULES:
1. Generate only SELECT queries.
2. Use only existing tables and columns.
3. Never invent table or column names.
4. Use correct JOIN conditions.
5. Never generate INSERT, UPDATE, DELETE, DROP,
   ALTER or other modification queries.
6. Return only the SQL query.
7. Do not include markdown code blocks.
"""

        # Generate SQL using Gemini
        sql_query = self.llm.generate_response(prompt)

        sql_query = sql_query.strip()

        # Remove markdown code blocks if present
        sql_query = re.sub(
            r"^```(?:sql)?\s*|\s*```$",
            "",
            sql_query,
            flags=re.IGNORECASE
        ).strip()

        if not sql_query:
            raise ValueError(
                "Unable to generate SQL for this question."
            )

        # Validate generated SQL
        if not self.validator.validate_sql(sql_query):
            raise ValueError(
                "Generated SQL query failed security validation."
            )

        return sql_query

    # ------------------------------------------------
    # 4. Generate and execute SQL
    # ------------------------------------------------
    def generate_and_execute(self, question):

        sql_query = self.generate_sql(question)

        print("\nGenerated SQL Query:")
        print(sql_query)

        df = self.db.execute_query(sql_query)

        return sql_query, df
