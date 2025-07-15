from amqp import exceptions as amqp_exc
from kombu import Exchange, Queue
from kombu import exceptions as kombu_exc
from quantum_notify_auth.constants import KAFKA_RECOVERY_QUEUE, KAFKA_RECOVERY_TASK
from quantum_notify_auth.exceptions import AppException

from app.celery_app import celery


def send_to_retry_queue(
    data: dict,
    queue: str = KAFKA_RECOVERY_QUEUE,
    queue_type: str = "direct",
    task_name: str = KAFKA_RECOVERY_TASK,
):
    data["metadata"] = {**data.get("metadata", {}), "queue": queue}
    try:
        celery.send_task(
            task_name,
            kwargs=data,
            queue=Queue(
                name=queue,
                exchange=Exchange(queue, type=queue_type),
                routing_key=queue,
            ).name,
        )
    except (kombu_exc.KombuError, amqp_exc.AMQPError) as exc:
        raise AppException.InternalServerException(
            error_message=f"CeleryBrokerError({exc})",
            context=f"CeleryBrokerError({exc})",
        )
