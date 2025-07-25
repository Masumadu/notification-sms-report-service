from typing import List

from fastapi_pagination import Params, paginate
from quantum_notify_auth.constants import (
    DEVELOPMENT_ENVIRONMENT,
    KAFKA_RECOVERY_QUEUE,
    SMS_DELIVERED_STATUS,
    SMS_DISPATCH_FEEDBACK,
    SMS_STATUS_TRACKER,
    UAT_ENVIRONMENT,
    SmsFeedbackStatusEnum,
    SortOrderEnum,
)
from quantum_notify_auth.exceptions import AppException, error_log
from quantum_notify_auth.utils import (
    SmsFeedbackValidator,
    SmsRecipientFeedbackValidator,
    delivery_duration,
    generate_sms_limit_cache_key,
    remove_none_fields,
)

from app.models import DeliveryReportModel
from app.producer import KafkaPublisher
from app.repositories import (
    CallbackHistoryRepository,
    DeliveryReportRepository,
    SmsReportRepository,
    StatusHistoryRepository,
)
from app.services import RedisService
from config import settings


class DeliveryReportController:
    def __init__(
        self,
        delivery_report_repository: DeliveryReportRepository,
        sms_report_repository: SmsReportRepository,
        status_history_repository: StatusHistoryRepository,
        callback_history_repository: CallbackHistoryRepository,
        redis_service: RedisService,
    ):
        self.delivery_report_repository = delivery_report_repository
        self.sms_report_repository = sms_report_repository
        self.status_history_repository = status_history_repository
        self.callback_history_repository = callback_history_repository
        self.redis_server = redis_service
        self.retry_status = {}

    def get_all_report(self, page_params: Params, query_params: dict) -> paginate:
        return self.delivery_report_repository.advance_query(
            keyword=query_params.get("keyword"),
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            paginate_data=True,
            page_params=page_params,
        )

    def get_sms_report(
        self, sms_id: str, page_params: Params, query_params: dict
    ) -> paginate:
        return self.sms_report_repository.advance_query(
            keyword=query_params.get("keyword"),
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields({"sms_id": sms_id}),
            paginate_data=True,
            page_params=page_params,
        )

    def get_recipient_report(
        self,
        sms_id: str,
        recipient: str,
        page_params: Params,
        query_params: dict,
    ) -> paginate:
        return self.delivery_report_repository.advance_query(
            keyword=query_params.get("keyword"),
            date_filter={
                "date": query_params.get("date"),
                "min_date": query_params.get("min_date"),
                "max_date": query_params.get("max_date"),
                "column": query_params.get("date_column"),
            },
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            filter_params=remove_none_fields(
                {
                    "sms_id": sms_id,
                    "recipient": recipient,
                }
            ),
            paginate_data=True,
            page_params=page_params,
        )

    def get_report_status(self, report_id: str) -> paginate:
        return self.status_history_repository.find_all(
            filter_param={"report_id": report_id}
        )

    def recipient_report(self, obj_data: dict):
        responses = obj_data.get("responses")
        user_id = obj_data.get("user_id")
        sms_id = obj_data.get("sms_id")
        batch_id = obj_data.get("batch_id")
        webhook_url = obj_data.get("webhook_url")
        feedback = []
        sms_limit_cache_key = generate_sms_limit_cache_key(user_id)
        for response in responses:
            delivery_report = self.delivery_report_repository.create(
                obj_in={
                    "user_id": user_id,
                    "sms_id": sms_id,
                    "batch_id": batch_id,
                    "recipient": response.get("recipient"),
                    "recipient_id": response.get("recipient_id"),
                    "tracker_id": response.get("tracker_id"),
                    "route": obj_data.get("route"),
                    "submit_date": response.get("submit_date"),
                    "status": response.get("status"),
                    "message_id": response.get("message_id"),
                    "message_ack_date": response.get("message_ack_date"),
                    "message_status": response.get("message_status"),
                    "message_status_date": response.get("message_status_date"),
                    "is_final_status": response.get("final_status"),
                    "error": response.get("error"),
                    "comment": response.get("comment"),
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
            feedback.append(
                SmsRecipientFeedbackValidator(
                    id_=response.get("recipient_id"),
                    number=response.get("recipient"),
                    status=response.get("feedback"),
                )
            )
            self.delivery_duration(delivery_report)
            self.sms_status(
                user_id=user_id,
                report_id=delivery_report.id,
                sms_id=sms_id,
                batch_id=batch_id,
                data={
                    "status": response.get("message_status"),
                    "status_date": response.get("message_status_date"),
                },
            )
        self.sms_report(
            user_id=user_id,
            sms_id=sms_id,
            batch_id=batch_id,
            total_recipients=len(responses),
            webhook_url=obj_data.get("webhook_url"),
        )
        self.publish_feedback(
            data={
                "user_id": user_id,
                "sms_id": sms_id,
                "batch_id": batch_id,
                "webhook_url": webhook_url,
            },
            feedback=feedback,
        )
        if settings.app_env in [UAT_ENVIRONMENT, DEVELOPMENT_ENVIRONMENT]:
            sms_report_success_count = (
                DeliveryReportModel.count_successful_user_deliveries_per_month(user_id)
            )
            self.redis_server.set(
                sms_limit_cache_key, sms_report_success_count, ex=60 * 60 * 24 * 40
            )

    def sms_report(
        self,
        user_id: str,
        sms_id: str,
        batch_id: str,
        webhook_url: str,
        total_recipients: int,
    ):
        successful = DeliveryReportModel.sms_report_successful(sms_id=sms_id)
        total_count = DeliveryReportModel.sms_report(sms_id=sms_id)
        try:
            self.sms_report_repository.update(
                filter_params={"sms_id": sms_id},
                obj_in={
                    "success_count": successful,
                    "failure_count": total_count - successful,
                },
                suppress_log=True,
            )
        except AppException.NotFoundException:
            self.sms_report_repository.create(
                obj_in={
                    "user_id": user_id,
                    "sms_id": sms_id,
                    "batch_id": batch_id,
                    "webhook_url": webhook_url,
                    "success_count": successful,
                    "failure_count": total_recipients - successful,
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
        return None

    def sms_status(
        self, user_id: str, report_id: str, sms_id: str, batch_id: str, data: dict
    ):
        status_data = {
            "sms_id": sms_id,
            "batch_id": batch_id,
            "report_id": report_id,
            "current_status": data.get("status"),
            "status_date": data.get("status_date"),
            "status_detail": data.get("status_detail"),
            "created_by": user_id,
            "updated_by": user_id,
        }
        try:
            existing_status = self.status_history_repository.advance_query(
                sort_param={"order": SortOrderEnum.desc.value, "column": "created_at"},
                filter_params={"report_id": report_id},
                many=False,
                paginated_objects=False,
                suppress_log=True,
            )
            status_data["previous_status"] = existing_status.current_status
        except AppException.NotFoundException:
            status_data["previous_status"] = None
        self.status_history_repository.create(obj_in=status_data)
        return None

    def sms_callback(self, obj_data: dict):
        try:
            existing_callback = self.callback_history_repository.find_by_id(
                obj_id=obj_data.get("callback_id"), suppress_log=True
            )
            return self.callback_history_repository.update_by_id(
                obj_id=existing_callback.id,
                obj_in={
                    "retry_count": existing_callback.retry_count + 1,
                    "status_code": obj_data.get("status"),
                    "is_successful": obj_data.get("success"),
                    "error": obj_data.get("error"),
                    "comment": obj_data.get("comment"),
                },
            )
        except AppException.NotFoundException:
            return self.callback_history_repository.create(
                obj_in={
                    "id": obj_data.get("callback_id"),
                    "sms_id": obj_data.get("sms_id"),
                    "feedback_count": obj_data.get("feedback_count"),
                    "url": obj_data.get("url"),
                    "status_code": obj_data.get("status"),
                    "is_successful": obj_data.get("success"),
                    "retry_count": obj_data.get("retry"),
                    "error": obj_data.get("error"),
                    "comment": obj_data.get("comment"),
                    "created_by": obj_data.get("user_id"),
                    "updated_by": obj_data.get("user_id"),
                }
            )

    def sms_callback_history(self, sms_id: str, page_params: Params):
        return self.callback_history_repository.find_all(
            filter_param={"sms_id": sms_id}, paginate_data=True, page_params=page_params
        )

    def sms_status_report(self, obj_data: dict, metadata: dict):
        key = "tracker_id" if obj_data.get("tracker_id") else "message_id"
        filter_param = {key: obj_data.get(key)}
        try:
            self.retry_status[key] = self.retry_status.get(key, 0) + 1
            delivery_report = self.delivery_report_repository.update(
                filter_params=filter_param,
                obj_in={
                    "status": obj_data.get("status"),
                    "message_id": obj_data.get("message_id"),
                    "message_status": obj_data.get("message_status"),
                    "message_status_date": obj_data.get("message_status_date"),
                    "delivery_duration_sec": obj_data.get("delivery_duration"),
                    "is_final_status": obj_data.get("final_status"),
                    "error": obj_data.get("error"),
                },
                suppress_log=True,
            )
        except AppException.NotFoundException:
            if self.retry_status.get(key) <= 5:
                self.publish_status(obj_data, metadata)
            else:
                self.retry_status.pop(key, None)
        else:
            try:
                self.sms_status(
                    user_id=delivery_report.user_id,
                    report_id=delivery_report.id,
                    sms_id=delivery_report.sms_id,
                    batch_id=delivery_report.batch_id,
                    data={
                        "status": delivery_report.message_status,
                        "status_date": delivery_report.message_status_date,
                    },
                )
                self.delivery_duration(delivery_report)
                sms_report = self.sms_report_repository.find(
                    filter_param={"sms_id": delivery_report.sms_id}, suppress_log=True
                )
                self.publish_feedback(
                    data={
                        "user_id": delivery_report.user_id,
                        "sms_id": delivery_report.sms_id,
                        "batch_id": delivery_report.batch_id,
                        "webhook_url": sms_report.webhook_url,
                    },
                    feedback=[
                        SmsRecipientFeedbackValidator(
                            id_=delivery_report.recipient_id,
                            number=delivery_report.recipient,
                            status=self.tracker_status(obj_data.get("message_status")),
                        )
                    ],
                )
            except AppException.NotFoundException:
                pass

    # noinspection PyMethodMayBeStatic
    def tracker_status(self, status):
        if status in SMS_DELIVERED_STATUS:
            return SmsFeedbackStatusEnum.delivered.value
        return SmsFeedbackStatusEnum.not_delivered.value

    def delivery_duration(self, delvry_report):
        if delvry_report.message_status in SMS_DELIVERED_STATUS:
            self.delivery_report_repository.update_by_id(
                obj_id=delvry_report.id,
                obj_in={
                    "delivery_duration_sec": delivery_duration(
                        ack_date=delvry_report.submit_date,
                        final_date=delvry_report.message_status_date,
                    )
                },
            )
        return None

    # noinspection PyMethodMayBeStatic
    def publish_feedback(
        self, data: dict, feedback: List[SmsRecipientFeedbackValidator]
    ):
        from app.tasks import send_to_recovery_queue

        if data.get("webhook_url"):
            message = {
                "data": SmsFeedbackValidator(
                    user_id=data.get("user_id"),
                    sms_id=data.get("sms_id"),
                    batch_id=data.get("batch_id"),
                    webhook_url=data.get("webhook_url"),
                    feedback=feedback,
                ),
                "metadata": {"topic": SMS_DISPATCH_FEEDBACK},
            }
            try:
                KafkaPublisher.publish_to_kafka(
                    topic=SMS_DISPATCH_FEEDBACK, value=message
                )
            except AppException.BadRequestException:
                send_to_recovery_queue(data=message, queue=KAFKA_RECOVERY_QUEUE)
                error_log(
                    f"FeedbackPublishError{data.get('sms_id'), data.get('batch_id'), feedback}"
                )

    # noinspection PyMethodMayBeStatic
    def publish_status(self, data: dict, metadata: dict):
        from app.tasks import send_to_recovery_queue

        message = {"data": data, "metadata": metadata}
        try:
            KafkaPublisher.publish_to_kafka(topic=SMS_STATUS_TRACKER, value=message)
        except AppException.BadRequestException:
            send_to_recovery_queue(data=message, queue=KAFKA_RECOVERY_QUEUE)
