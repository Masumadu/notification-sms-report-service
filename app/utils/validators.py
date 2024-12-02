from typing import List, TypedDict


def remove_none_fields(data: dict):
    data = {key: value for key, value in data.items() if value not in ["", None]}
    return data


class RecipientFeedback(TypedDict):
    id_: str
    number: str
    status: str


class FeedbackValidator(TypedDict):
    user_id: str
    sms_id: str
    webhook_url: str
    feedback: List[RecipientFeedback]
