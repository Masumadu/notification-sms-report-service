from unittest import mock

import pytest
from fastapi_pagination import Page, Params

from app.models import CallbackHistoryModel
from tests.base_test_case import BaseTestCase


class TestDeliveryReportController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_report(self, test_app):
        result = self.delivery_report_controller.get_all_report(
            page_params=Params(),
            query_params={},
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_sms_report(self, test_app):
        result = self.delivery_report_controller.get_sms_report(
            sms_id=str(self.sms_report_model.id),
            page_params=Params(),
            query_params={},
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_recipient_report(self, test_app):
        result = self.delivery_report_controller.get_recipient_report(
            sms_id=str(self.sms_report_model.id),
            recipient=self.delivery_model.recipient,
            page_params=Params(),
            query_params={},
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_report_status(self, test_app):
        result = self.delivery_report_controller.get_report_status(
            report_id=self.delivery_model.id
        )

        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_recipient_report(self, test_app):
        result = self.delivery_report_controller.recipient_report(
            obj_data=self.delivery_test_data.recipient_report
        )

        assert result is None

    @pytest.mark.controller
    def test_sms_callback_history(self, test_app):
        result = self.delivery_report_controller.sms_callback_history(
            sms_id=str(self.sms_report_model.sms_id), page_params=Params()
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_sms_callback(self, test_app):
        result = self.delivery_report_controller.sms_callback(
            obj_data=self.delivery_test_data.add_callback
        )

        assert result
        assert isinstance(result, CallbackHistoryModel)

    @pytest.mark.controller
    def test_sms_status_report(self, test_app):
        result = self.delivery_report_controller.sms_status_report(
            obj_data=self.delivery_test_data.status_report(), metadata={}
        )
        assert not result

    @pytest.mark.controller
    def test_sms_status_report_not_found_exc(self, test_app):
        result = self.delivery_report_controller.sms_status_report(
            obj_data=self.delivery_test_data.status_report(msg_id="invalid"), metadata={}
        )
        assert not result

    @pytest.mark.controller
    @mock.patch(
        "app.controllers.v1.delivery_report_controller.KafkaPublisher.publish_to_kafka"
    )
    def test_kafka_exc(self, kafka_mock, test_app):
        kafka_mock.side_effect = self.mock_kafka_exception
        result = self.delivery_report_controller.recipient_report(
            obj_data=self.delivery_test_data.recipient_report
        )

        assert result is None
