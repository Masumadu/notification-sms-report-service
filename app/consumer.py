import json
import os
import sys

import pinject
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from loguru import logger as loguru_logger

# Add "app" root to PYTHONPATH so we can import from app i.e. from app import create_app.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from quantum_notify_auth.exceptions import AppExceptionCase  # noqa: E402

from app import create_app  # noqa: E402
from app.services import RedisService
from config import settings  # noqa: E402

if __name__ == "__main__":
    loguru_logger.info("CONNECTING TO KAFKA SERVER")
    try:
        consumer = KafkaConsumer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split("|"),
            auto_offset_reset="earliest",
            group_id=settings.kafka_consumer_group,
            security_protocol=settings.kafka_security_protocol,
            sasl_mechanism=settings.kafka_sasl_mechanism,
            sasl_plain_username=settings.kafka_server_username,
            sasl_plain_password=settings.kafka_server_password,
            enable_auto_commit=False,
        )
    except KafkaError as exc:
        loguru_logger.error(f"KafkaError({exc}) occurred while connecting")
    else:
        subscriptions = settings.kafka_subscriptions.split("|")
        consumer.subscribe(subscriptions)
        loguru_logger.info(f"Topic Subscription List: {subscriptions}")
        loguru_logger.info("AWAITING MESSAGES\n")

        app = create_app()
        # Create Application before importing from app
        from app.controllers.v1 import DeliveryReportController
        from app.repositories import (
            CallbackHistoryRepository,
            DeliveryReportRepository,
            SmsReportRepository,
            StatusHistoryRepository,
        )

        for msg in consumer:
            message = json.loads(msg.value)
            data, metadata = message.get("data"), message.get("metadata")
            sms_id = (
                data.get("sms_id") or data.get("tracker_id") or data.get("message_id")
            )
            batch_id = data.get("batch_id") or data.get("message_id")
            loguru_logger.info(
                f"SmsReport[{settings.app_name}({settings.app_env}) | Sms{sms_id, batch_id} | Received]"  # noqa
            )
            obj_graph = pinject.new_object_graph(
                modules=None,
                classes=[
                    DeliveryReportController,
                    DeliveryReportRepository,
                    SmsReportRepository,
                    StatusHistoryRepository,
                    CallbackHistoryRepository,
                    RedisService,
                ],
            )
            report_controller: DeliveryReportController = obj_graph.provide(
                DeliveryReportController
            )
            try:
                if "responses" in data:
                    report_controller.recipient_report(obj_data=data)
                elif "url" in data:
                    report_controller.sms_callback(obj_data=data)
                else:
                    report_controller.sms_status_report(obj_data=data, metadata=metadata)
                loguru_logger.info(
                    f"SmsReport[{settings.app_name}({settings.app_env}) | Sms{sms_id, batch_id} | Successful]"  # noqa
                )
            except AppExceptionCase:
                loguru_logger.error(
                    f"SmsReport[{settings.app_name}({settings.app_env}) | Sms{sms_id, batch_id} | Failed]"  # noqa
                )
            consumer.commit()
            loguru_logger.info(
                f"SmsReport[{settings.app_name}({settings.app_env}) | Sms{sms_id, batch_id} | Offset_Commit_Successful]\n"  # noqa
            )
