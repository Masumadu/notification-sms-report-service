import uuid

import sqlalchemy as sa

from app.core.database import Base

from .base_model import BaseModel


class StatusHistoryModel(Base, BaseModel):
    __tablename__ = "sms_status_history"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    sms_id = sa.Column(sa.String, nullable=False, index=True)
    task_id = sa.Column(sa.String, nullable=False, index=True)
    report_id = sa.Column(
        sa.ForeignKey("sms_delivery_reports.id"), nullable=False, index=True
    )
    previous_status = sa.Column(sa.String, nullable=True)
    current_status = sa.Column(sa.String, nullable=True)
    status_date = sa.Column(sa.DateTime(timezone=True), nullable=True)
    status_detail = sa.Column(sa.String, nullable=True)
