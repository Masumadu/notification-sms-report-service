import uuid
from typing import List

import pinject
from fastapi import APIRouter, Depends, Request
from fastapi_pagination import Page, Params
from quantum_notify_auth import AuthorizeRequest

from app.controllers.v1 import DeliveryReportController
from app.repositories import (
    CallbackHistoryRepository,
    DeliveryReportRepository,
    SmsReportRepository,
    StatusHistoryRepository,
)
from app.schema.v1 import (
    CallbackHistorySchema,
    DeliveryReportSchema,
    QuerySchema,
    SmsReportSchema,
    StatusHistorySchema,
)

delivery_report_router = APIRouter()
delivery_report_base_url = "/sms/api/v1/delivery"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[
        DeliveryReportController,
        DeliveryReportRepository,
        SmsReportRepository,
        StatusHistoryRepository,
        CallbackHistoryRepository,
    ],
)
report_controller: DeliveryReportController = obj_graph.provide(DeliveryReportController)


@delivery_report_router.get(
    "",
    response_model=Page[DeliveryReportSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_all_report(
    request: Request,
    query_params: QuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return report_controller.get_all_report(
        auth_user=request.state.auth_user,
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@delivery_report_router.get(
    "/{sms_id}",
    response_model=Page[SmsReportSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_sms_report(
    sms_id: uuid.UUID,
    request: Request,
    query_params: QuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return report_controller.get_sms_report(
        sms_id=str(sms_id),
        auth_user=request.state.auth_user,
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@delivery_report_router.get(
    "/{sms_id}/{phone}",
    response_model=Page[DeliveryReportSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_recipient_report(
    sms_id: uuid.UUID,
    phone: str,
    request: Request,
    query_params: QuerySchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return report_controller.get_recipient_report(
        sms_id=str(sms_id),
        recipient=phone,
        auth_user=request.state.auth_user,
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@delivery_report_router.get(
    "/{delivery_id}/history/status",
    response_model=List[StatusHistorySchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_report_status(delivery_id: uuid.UUID):
    return report_controller.get_report_status(report_id=str(delivery_id))


@delivery_report_router.get(
    "/{sms_id}/history/callback",
    response_model=Page[CallbackHistorySchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def sms_callback_history(sms_id: uuid.UUID, pagination: Params = Depends()):  # noqa
    return report_controller.sms_callback_history(
        sms_id=str(sms_id), page_params=pagination
    )
