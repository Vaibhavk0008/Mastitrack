
from sqlalchemy import inspect, text
from database import engine
from models import Animal
from schemas import AnimalCreate
from main import app

print("\n=== MASTITRACK BACKEND VERIFICATION ===\n")

# 1. Check FastAPI
print("1. FastAPI application: PASS")
print("   Title:", app.title)

# 2. Check PostgreSQL connection
with engine.connect() as connection:
    version = connection.execute(text("SELECT version()")).scalar()
    print("\n2. PostgreSQL connection: PASS")
    print("  ", version)

# 3. Check animals table
inspector = inspect(engine)

if not inspector.has_table("animals"):
    raise RuntimeError("FAIL: animals table does not exist")

columns = inspector.get_columns("animals")
print("\n3. Animals table: PASS")

for column in columns:
    print(f"   {column['name']}: {column['type']}")

# 4. Check SQLAlchemy model
assert Animal.__tablename__ == "animals"
print("\n4. Animal model: PASS")

# 5. Check input validation
sample = AnimalCreate(
    animal_tag="VERIFY-001",
    species="cow",
    breed="Holstein Friesian",
    age_months=36,
)
print("\n5. Input validation: PASS")

# 6. Check API routes
routes = {
    (method, route.path)
    for route in app.routes
    for method in getattr(route, "methods", set())
}

for route in [("GET", "/"), ("POST", "/animals")]:
    if route not in routes:
        raise RuntimeError(f"FAIL: Missing route {route}")
    print(f"   {route[0]} {route[1]}: PASS")

print("\n=== VERIFICATION COMPLETED ===")
print("No animals were inserted or modified.")
