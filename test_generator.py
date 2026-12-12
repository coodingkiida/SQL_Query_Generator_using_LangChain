
from sql_generator import SQLGenerator

generator = SQLGenerator()

try:

    question = input("Enter your question: ")

    sql = generator.generate_sql(question)

    print("\nGenerated SQL Query:")
    print(sql)

    print("\nSQL validation successful!")

except ValueError as e:

    print("\nError:", e)

finally:

    generator.db.conn.close()
