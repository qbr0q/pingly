from taskiq_redis import RedisStreamBroker, RedisAsyncResultBackend
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource

from app.core import config
from app.taskiq.middlewares import TaskErrorLoggingMiddleware


redis_url = config.redis.url
result_backend = RedisAsyncResultBackend(
    redis_url=redis_url,
    result_ex_time=300
)

broker = RedisStreamBroker(url=redis_url).with_result_backend(result_backend)
broker.with_middlewares(TaskErrorLoggingMiddleware())

scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker)]
)
