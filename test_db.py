from db_helper import DbHelper

db = DbHelper()

schema_text = db.get_schema_as_text()

print("\nDatabase Schema:")
print(schema_text)

db.conn.close()