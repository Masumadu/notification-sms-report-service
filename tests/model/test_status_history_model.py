import pytest

from app.models import StatusHistoryModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestStatusHistoryModel(BaseTestCase):
    @pytest.mark.model
    def test_status_history_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(StatusHistoryModel).get(
                self.status_history_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "sms_id")
        assert hasattr(result, "batch_id")
        assert hasattr(result, "report_id")
        assert hasattr(result, "previous_status")
        assert hasattr(result, "current_status")
        assert hasattr(result, "status_date")
        assert hasattr(result, "status_detail")
        assert hasattr(result, "created_at")
        assert hasattr(result, "created_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_at")
        assert hasattr(result, "deleted_by")
