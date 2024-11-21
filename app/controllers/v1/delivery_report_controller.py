from fastapi_pagination import Params, paginate

from app.core.exceptions import AppException
from app.models import DeliveryReportModel
from app.repositories import (
    CallbackHistoryRepository,
    DeliveryReportRepository,
    SmsReportRepository,
    StatusHistoryRepository,
)
from app.utils import remove_none_fields


class DeliveryReportController:
    def __init__(
        self,
        delivery_report_repository: DeliveryReportRepository,
        sms_report_repository: SmsReportRepository,
        status_history_repository: StatusHistoryRepository,
        callback_history_repository: CallbackHistoryRepository,
    ):
        self.delivery_report_repository = delivery_report_repository
        self.sms_report_repository = sms_report_repository
        self.status_history_repository = status_history_repository
        self.callback_history_repository = callback_history_repository

    def get_all_report(
        self, auth_user: dict, page_params: Params, query_params: dict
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
            filter_params=remove_none_fields({"user_id": auth_user.get("id")}),
            paginate_data=True,
            page_params=page_params,
        )

    def get_sms_report(
        self, auth_user: dict, sms_id: str, page_params: Params, query_params: dict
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
            filter_params=remove_none_fields(
                {"user_id": auth_user.get("id"), "sms_id": sms_id}
            ),
            paginate_data=True,
            page_params=page_params,
        )

    def get_recipient_report(
        self,
        auth_user: dict,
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
                    "user_id": auth_user.get("id"),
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
        task_id = obj_data.get("task_id")
        for response in responses:
            delivery_report = self.delivery_report_repository.create(
                obj_in={
                    "user_id": user_id,
                    "sms_id": sms_id,
                    "task_id": task_id,
                    "recipient": response.get("recipient"),
                    "route": obj_data.get("route"),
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
            if delivery_report.status == "successful":
                self.sms_status(
                    user_id=user_id,
                    report_id=delivery_report.id,
                    sms_id=sms_id,
                    task_id=task_id,
                    data={
                        "status": response.get("message_status"),
                        "status_date": response.get("message_status_date"),
                    },
                )
        self.sms_report(user_id, sms_id, task_id, obj_data.get("total_recipients"))

    def sms_report(self, user_id: str, sms_id: str, task_id: str, total_recipients: int):
        successful = DeliveryReportModel.sms_report(sms_id, status="successful")
        try:
            self.sms_report_repository.update(
                filter_params={"sms_id": sms_id},
                obj_in={
                    "success_count": successful,
                    "failure_count": total_recipients - successful,
                },
            )
        except AppException.NotFoundException:
            self.sms_report_repository.create(
                obj_in={
                    "user_id": user_id,
                    "sms_id": sms_id,
                    "task_id": task_id,
                    "success_count": successful,
                    "failure_count": total_recipients - successful,
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
        return None

    def sms_status(
        self, user_id: str, report_id: str, sms_id: str, task_id: str, data: dict
    ):
        status_data = {
            "sms_id": sms_id,
            "task_id": task_id,
            "report_id": report_id,
            "current_status": data.get("status"),
            "status_date": data.get("status_date"),
            "status_detail": data.get("status_detail"),
            "created_by": user_id,
            "updated_by": user_id,
        }
        try:
            existing_status = self.status_history_repository.find(
                filter_param={"report_id": report_id}
            )
            status_data["previous_status"] = existing_status.previous_status
        except AppException.NotFoundException:
            status_data["previous_status"] = None
        self.status_history_repository.create(obj_in=status_data)
        return None

    def sms_callback(self, obj_data: dict):
        return self.callback_history_repository.create(
            obj_in={
                "sms_id": obj_data.get("sms_id"),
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
