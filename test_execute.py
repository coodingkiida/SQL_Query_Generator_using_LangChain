from db_helper import DbHelper

db = DbHelper()

try:
    query = """
        SELECT name, salary
        FROM employees
        LIMIT 5
    """

    df = db.execute_query(query)

    print("\nQuery Results:")
    print(df)

    print("\nNumber of rows:", len(df))

finally:
    db.conn.close()