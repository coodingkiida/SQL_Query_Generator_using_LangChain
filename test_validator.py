from sql_validator import SQLValidator

validator = SQLValidator()

queries = [
    "SELECT * FROM employees",
    "DELETE FROM employees",
    "DROP TABLE employees",
    "UPDATE employees SET salary = 0",
    "SELECT name FROM employees WHERE salary > 50000"
]

for query in queries:

    result = validator.validate_sql(query)

    print(f"\nQuery: {query}")
    print(f"Valid: {result}")