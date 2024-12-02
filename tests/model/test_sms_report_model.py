import pytest

from app.models import SmsReportModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestSmsReportModel(BaseTestCase):
    @pytest.mark.model
    def test_sms_report_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(SmsReportModel).get(self.sms_report_model.id)
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "sms_id")
        assert hasattr(result, "batch_id")
        assert hasattr(result, "success_count")
        assert hasattr(result, "failure_count")
        assert hasattr(result, "created_at")
        assert hasattr(result, "created_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_at")
        assert hasattr(result, "deleted_by")
