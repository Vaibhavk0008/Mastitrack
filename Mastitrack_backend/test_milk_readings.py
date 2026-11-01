
from sqlalchemy import inspect
from database import engine

inspector = inspect(engine)

if not inspector.has_table("milk_readings"):
    raise RuntimeError("Milk readings table does not exist!")

print("Milk readings table exists!")

for column in inspector.get_columns("milk_readings"):
    print(f"{column['name']} : {column['type']}")
