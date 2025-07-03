import pytest

from app.models import DeliveryReportModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestDeliveryReportModel(BaseTestCase):
    @pytest.mark.model
    def test_delivery_report_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(DeliveryReportModel).get(self.delivery_model.id)
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "user_id")
        assert hasattr(result, "sms_id")
        assert hasattr(result, "batch_id")
        assert hasattr(result, "recipient")
        assert hasattr(result, "route")
        assert hasattr(result, "status")
        assert hasattr(result, "message_id")
        assert hasattr(result, "message_ack_date")
        assert hasattr(result, "message_status")
        assert hasattr(result, "message_status_date")
        assert hasattr(result, "is_final_status")
        assert hasattr(result, "delivery_duration_sec")
        assert hasattr(result, "error")
        assert hasattr(result, "comment")
        assert hasattr(result, "created_at")
        assert hasattr(result, "created_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_at")
        assert hasattr(result, "deleted_by")

    @pytest.mark.model
    def test_delivery_count(self, test_app):
        result = DeliveryReportModel.count_successful_user_deliveries_per_month(
            self.delivery_model.user_id
        )
        assert not result
