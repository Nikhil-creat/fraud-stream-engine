import asyncio, json, random, time, uuid
from aiokafka import AIOKafkaProducer
async def main():
    p = AIOKafkaProducer(bootstrap_servers="redpanda:9092"); await p.start()
    for i in range(200):
        tx = {"id": str(uuid.uuid4()), "account": f"ACCT-{random.randint(1,8)}", "device": f"d{random.randint(1,8)}",
              "amount": random.uniform(10, 400), "ts": time.time()}
        await p.send_and_wait("transactions.raw", json.dumps(tx).encode())
        await asyncio.sleep(0.1)
    await p.send_and_wait("transactions.raw", b"{broken")   # should land in the DLQ
    await p.stop()
asyncio.run(main())
