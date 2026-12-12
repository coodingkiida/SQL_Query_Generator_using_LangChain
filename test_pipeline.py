
from sql_generator import SQLGenerator

generator = SQLGenerator()

try:

    question = input("Ask your database question: ")

    sql_query, df = generator.generate_and_execute(question)

    print("\nQuery Results:")
    print(df)

    print("\nTotal Records:", len(df))

except Exception as e:

    print("\nError:", e)

finally:

    generator.db.conn.close()
