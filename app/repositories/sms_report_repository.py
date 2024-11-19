from app.core.repository import SQLBaseRepository
from app.models import SmsReportModel


class SmsReportRepository(SQLBaseRepository):
    model = SmsReportModel
    object_name = "sms report"
