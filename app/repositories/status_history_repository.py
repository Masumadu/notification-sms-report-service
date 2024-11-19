from app.core.repository import SQLBaseRepository
from app.models import StatusHistoryModel


class StatusHistoryRepository(SQLBaseRepository):
    model = StatusHistoryModel
    object_name = "status history"
