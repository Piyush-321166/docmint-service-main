import logging
from docmintservice.repo.datasource import Base, engine
from docmintservice.model.folder_record import FolderRecord
from docmintservice.model.document_record import Document

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("create_tables")

def main():
    try:
        logger.info("Starting table creation...")

        # Create all tables defined in SQLAlchemy models
        Base.metadata.create_all(bind=engine)

        logger.info("Tables created successfully.")
    except Exception as e:
        logger.error(f"Error creating tables: {str(e)}")

if __name__ == "__main__":
    main()

