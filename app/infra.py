import asyncio, json, os
from contextlib import asynccontextmanager

db = redis = producer = None

async def save(a):
    if db: await db.execute("INSERT INTO alerts VALUES($1,$2,'OPEN') ON CONFLICT DO NOTHING", a["id"], json.dumps(a))
    if producer: await producer.send_and_wait("fraud.alerts", json.dumps(a).encode())

async def set_status(aid, status):
    if db: await db.execute("UPDATE alerts SET status=$2 WHERE id=$1", aid, status)

async def duplicate(tx_id):
    return bool(redis) and not await redis.set("tx:" + tx_id, 1, nx=True, ex=86400)

async def consume(consumer, handle):
    async for m in consumer:
        try:
            await handle(json.loads(m.value))
        except Exception as e:
            await producer.send_and_wait("transactions.dlq", json.dumps(
                {"raw": m.value.decode(errors="replace"), "error": str(e)}).encode())

@asynccontextmanager
async def start(handle, alerts):
    global db, redis, producer
    consumer = task = None
    if url := os.getenv("DATABASE_URL"):
        import asyncpg
        db = await asyncpg.create_pool(url)
        await db.execute("CREATE TABLE IF NOT EXISTS alerts(id text PRIMARY KEY, data jsonb, status text)")
        for r in await db.fetch("SELECT data, status FROM alerts LIMIT 500"):
            a = json.loads(r["data"]); a["status"] = r["status"]; alerts[a["id"]] = a
    if url := os.getenv("REDIS_URL"):
        from redis.asyncio import from_url
        redis = from_url(url)
    if servers := os.getenv("KAFKA_BOOTSTRAP"):
        from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
        producer = AIOKafkaProducer(bootstrap_servers=servers)
        consumer = AIOKafkaConsumer("transactions.raw", bootstrap_servers=servers, group_id="scorer", auto_offset_reset="earliest")
        await producer.start(); await consumer.start()
        task = asyncio.create_task(consume(consumer, handle))
    yield
    if task: task.cancel(); await consumer.stop(); await producer.stop()
    if db: await db.close()
    if redis: await redis.aclose()
