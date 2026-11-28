
from app.core.postgres import Base, engine
from app.models import Incident, Service


def initialize_database():
    """Create all registered database tables."""

    Base.metadata.create_all(bind=engine)

    print("CloudPulse PostgreSQL tables created successfully.")

    print("\nAvailable tables:")
    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    initialize_database()
