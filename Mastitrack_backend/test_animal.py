
from sqlalchemy import inspect
from database import engine

inspector = inspect(engine)

if inspector.has_table("animals"):
    print("Animals table exists!")

    for column in inspector.get_columns("animals"):
        print(f"{column['name']} : {column['type']}")
else:
    print("Animals table not found!")
