from fastapi import FastAPI

from .endpoints import delivery_report_base_url, delivery_report_router


def init_api_v1(app: FastAPI):
    app.include_router(
        router=delivery_report_router,
        tags=["Delivery Report"],
        prefix=delivery_report_base_url,
    )
