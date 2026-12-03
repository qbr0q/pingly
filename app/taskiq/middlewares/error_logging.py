import logging
from typing import Any

from taskiq import TaskiqMiddleware, TaskiqMessage, TaskiqResult

logger = logging.getLogger(__name__)


class TaskErrorLoggingMiddleware(TaskiqMiddleware):

    def on_error(
        self,
        message: TaskiqMessage,
        result: TaskiqResult[Any],
        exception: BaseException,
    ) -> None:
        logger.error(
            "Task failed | task=%s | task_id=%s",
            message.task_name,
            message.task_id,
            exc_info=(
                type(exception),
                exception,
                exception.__traceback__,
            ),
        )
