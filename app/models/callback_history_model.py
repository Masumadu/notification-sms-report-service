import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base

from .base_model import BaseModel


class CallbackHistoryModel(Base, BaseModel):
    __tablename__ = "callback_history"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    sms_id = sa.Column(sa.String, nullable=False, index=True)
    feedback_count = sa.Column(sa.Integer, nullable=True)
    url = sa.Column(sa.String, nullable=False)
    status_code = sa.Column(sa.Integer, nullable=False)
    is_successful = sa.Column(sa.Boolean, default=False)
    retry_count = sa.Column(sa.Integer, default=0)
    error = sa.Column(JSONB, nullable=True)
    comment = sa.Column(JSONB, nullable=True)
