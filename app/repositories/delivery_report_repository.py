from app.core.repository import SQLBaseRepository
from app.models import DeliveryReportModel


class DeliveryReportRepository(SQLBaseRepository):
    model = DeliveryReportModel
    object_name = "delivery report"
