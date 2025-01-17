from unittest import mock

import pytest

from app.api.api_v1.endpoints import delivery_report_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
@mock.patch("app.KafkaPublisher")
class TestDeliveryReportView(BaseTestCase):
    @pytest.mark.view
    def test_get_all_report(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.delivery_model.user_id)
            )
            response = test_client.get(
                f"{delivery_report_base_url}", headers=self.headers
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_sms_report(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.delivery_model.user_id)
            )
            response = test_client.get(
                f"{delivery_report_base_url}/{self.sms_report_model.id}",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_recipient_report(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.delivery_model.user_id)
            )
            response = test_client.get(
                f"{delivery_report_base_url}/{self.sms_report_model.id}/{self.delivery_model.recipient}",  # noqa
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_report_status(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.delivery_model.user_id)
            )
            response = test_client.get(
                f"{delivery_report_base_url}/{self.delivery_model.id}/history/status",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, list)

    @pytest.mark.view
    def test_sms_callback_history(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.delivery_model.user_id)
            )
            response = test_client.get(
                f"{delivery_report_base_url}/{self.sms_report_model.sms_id}/history/callback",
                headers=self.headers,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)
