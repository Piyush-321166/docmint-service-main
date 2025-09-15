# Python
from typing import Optional, List
from docmintservice.domain.business import Business
from docmintservice.mapper.business_mapper import map_business_record_to_business, map_business_to_business_record
from docmintservice.model.business_record import BusinessRecord
from docmintservice.repo.datasource import DataSource, Repo
from docmintservice.utils import loggerutil

logger = loggerutil.get_logger(__name__)

class BusinessRepo(Repo):
    def __init__(self, db: DataSource):
        super().__init__(db)

    def create_business(self, business: Business) -> Business:
        record = map_business_to_business_record(business)
        with self.db.get_session() as session:
            session.add(record)
            session.commit()
            session.refresh(record)
        return map_business_record_to_business(record)

    def get_business_by_id(self, business_id: str) -> Optional[BusinessRecord]:
        with self.db.get_session() as session:
            return session.query(BusinessRecord).filter(BusinessRecord.business_id == business_id).first()

    def list_businesses(self) -> List[BusinessRecord]:
        with self.db.get_session() as session:
            return session.query(BusinessRecord).all()

    def update_business(self, business_id: str, updated_data: dict) -> Optional[BusinessRecord]:
        with self.db.get_session() as session:
            business = session.query(BusinessRecord).filter(BusinessRecord.business_id == business_id).first()
            if business:
                for key, value in updated_data.items():
                    setattr(business, key, value)
                session.commit()
                session.refresh(business)
            return business

    def delete_business(self, business_id: str) -> bool:
        with self.db.get_session() as session:
            business = session.query(BusinessRecord).filter(BusinessRecord.business_id == business_id).first()
            if business:
                session.delete(business)
                session.commit()
                return True
            return False

    # def get_all_business_users(self, skip: int = 0, limit: int = 10) -> List[Business]:
    #     """
    #     Fetch paginated list of business users from the database.
    #     """
    #     try:
    #         records = (
    #             self.db.query(BusinessUserRecord)
    #             .offset(skip)
    #             .limit(limit)
    #             .all()
    #         )
    #         return [map_business_record_to_business(record) for record in records]
    #     except Exception as e:
    #         logger.exception("Error fetching all business users with pagination")
    #         return []
    #
    # def get_business_by_id(self, business_id: str) -> Optional[Business]:
    #     try:
    #         record = self.db.query(BusinessRecord).filter_by(business_user_id=business_id).first()
    #         return map_business_record_to_business(record) if record else None
    #     except Exception as e:
    #         logger.exception("Error fetching business user by id")
    #         return None
