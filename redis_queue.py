import redis
from rq import Queue
from config import Config

redis_conn = redis.Redis.from_url(Config.REDIS_URL)
queue = Queue("transactions", connection=redis_conn)