import os

import pytest
from fastapi.testclient import TestClient
from quantum_notify_auth import constants

from app.controllers.v1 import DeliveryReportController
from app.core.database import Base, engine, get_db_session
from app.models import (
    CallbackHistoryModel,
    DeliveryReportModel,
    SmsReportModel,
    StatusHistoryModel,
)
from app.repositories import (
    CallbackHistoryRepository,
    DeliveryReportRepository,
    SmsReportRepository,
    StatusHistoryRepository,
)
from tests.data import DeliveryTestData
from tests.utils import MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, redis_instance, mocker):
        app_env = os.getenv("APP_ENV")
        assert app_env == constants.TESTING_ENVIRONMENT, "set APP_ENV=testing"
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        Base.metadata.drop_all(bind=engine)
        redis_instance.get_client().flushdb()
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes(redis_instance=redis_instance)
        yield test_client
        Base.metadata.drop_all(bind=engine)
        redis_instance.get_client().flushdb()

    def setup_test_data(self):
        Base.metadata.create_all(bind=engine)
        self.delivery_test_data = DeliveryTestData()
        self.delivery_model = DeliveryReportModel(
            **self.delivery_test_data.existing_delivery
        )
        self.commit_data_model(self.delivery_model)
        self.sms_report_model = SmsReportModel(**self.delivery_test_data.existing_report)
        self.commit_data_model(self.sms_report_model)
        self.status_history_model = StatusHistoryModel(
            **self.delivery_test_data.existing_status
        )
        self.commit_data_model(self.status_history_model)
        self.callback_history_model = CallbackHistoryModel(
            **self.delivery_test_data.existing_callback
        )
        self.commit_data_model(self.callback_history_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self, redis_instance):
        self.delivery_report_repository = DeliveryReportRepository()
        self.sms_report_repository = SmsReportRepository()
        self.status_history_repository = StatusHistoryRepository()
        self.callback_history_repository = CallbackHistoryRepository()
        self.delivery_report_controller = DeliveryReportController(
            delivery_report_repository=self.delivery_report_repository,
            sms_report_repository=self.sms_report_repository,
            status_history_repository=self.status_history_repository,
            callback_history_repository=self.callback_history_repository,
            redis_service=redis_instance,
        )

    def setup_patches(self, mocker, **kwargs):
        mocker.patch(
            "quantum_notify_auth.utils.util.jwt.decode",
            return_value=self.mock_decode_token(str(self.delivery_model.user_id)),
        )
        mocker.patch("quantum_notify_auth.log.MailHandler.send_mail")
        mocker.patch(
            "app.controllers.v1.delivery_report_controller.KafkaPublisher.publish_to_kafka"
        )
        mocker.patch("app.tasks.send_to_recovery_queue")
