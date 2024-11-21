import pytest

from app.models import CallbackHistoryModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestCallbackHistoryModel(BaseTestCase):
    @pytest.mark.model
    def test_callback_history_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(CallbackHistoryModel).get(
                self.callback_history_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "sms_id")
        assert hasattr(result, "url")
        assert hasattr(result, "status_code")
        assert hasattr(result, "is_successful")
        assert hasattr(result, "retry_count")
        assert hasattr(result, "error")
        assert hasattr(result, "comment")
        assert hasattr(result, "created_at")
        assert hasattr(result, "created_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_at")
        assert hasattr(result, "deleted_by")
