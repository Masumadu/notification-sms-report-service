import uuid
from datetime import date, datetime

import sqlalchemy as sa
from quantum_notify_auth.constants import SmsDispatchStatusEnum
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base, get_db_session

from .base_model import BaseModel


class DeliveryReportModel(Base, BaseModel):
    __tablename__ = "sms_delivery_reports"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    user_id = sa.Column(sa.String, nullable=False)
    sms_id = sa.Column(sa.String, nullable=False)
    batch_id = sa.Column(sa.String, nullable=True)
    recipient = sa.Column(sa.String, nullable=False, index=True)
    recipient_id = sa.Column(sa.String, nullable=True)
    tracker_id = sa.Column(sa.String, nullable=True)
    route = sa.Column(sa.String, nullable=False, index=True)
    submit_date = sa.Column(
        sa.DateTime(timezone=True), nullable=False, server_default="now()"
    )
    status = sa.Column(sa.String, nullable=False)
    message_id = sa.Column(sa.String, nullable=True, index=True)
    message_ack_date = sa.Column(sa.DateTime(timezone=True), nullable=True)
    message_status = sa.Column(sa.String, nullable=True)
    message_status_date = sa.Column(sa.DateTime(timezone=True), nullable=True)
    is_final_status = sa.Column(sa.Boolean, nullable=False, default=False)
    delivery_duration_sec = sa.Column(sa.Numeric, nullable=True)
    error = sa.Column(JSONB, nullable=True)
    comment = sa.Column(JSONB, nullable=True)

    @classmethod
    def sms_report_successful(cls, sms_id: str):
        with get_db_session() as db_session:
            result = (
                db_session.query(sa.func.count(cls.recipient.distinct()))
                .filter(
                    sa.and_(
                        cls.sms_id == sms_id,
                        cls.status == SmsDispatchStatusEnum.successful.value,
                    )
                )
                .scalar()
            )
        return result

    @classmethod
    def sms_report(cls, sms_id: str):
        with get_db_session() as db_session:
            result = (
                db_session.query(sa.func.count(cls.recipient.distinct()))
                .filter(sa.and_(cls.sms_id == sms_id))
                .scalar()
            )
        return result

    @classmethod
    def count_successful_user_deliveries_per_month(cls, user_id: str):
        current_date = date.today().strftime("%Y-%m-%d")
        given_date = datetime.strptime(current_date, "%Y-%m-%d")
        year = given_date.year
        month = given_date.month
        with get_db_session() as db_session:
            result = (
                db_session.query(sa.func.count(cls.id))
                .filter(
                    sa.and_(
                        cls.user_id == user_id,
                        cls.status == SmsDispatchStatusEnum.successful.value,
                        sa.extract("year", cls.message_status_date) == year,
                        sa.extract("month", cls.message_status_date) == month,
                    )
                )
                .scalar()
            )
        return result
