from app.core.repository import SQLBaseRepository
from app.models import CallbackHistoryModel


class CallbackHistoryRepository(SQLBaseRepository):
    model = CallbackHistoryModel
    object_name = "callback history"
