import redis, os, time
from dotenv import load_dotenv

load_dotenv()

def connect_to_redis():
    while True:
        
        try:
            redis_client = redis.Redis(
            host=os.getenv("REDIS_HOST", "127.0.0.1"),
            port=int(os.getenv("REDIS_PORT", 6204)),
            password=os.getenv("REDIS_PASSWORD"),
            db=int(os.getenv("REDIS_DB", 0)),
            decode_responses=True,
            )
            redis_client.ping()
            print("Connected to Redis successfully!")
            return redis_client
        
        except redis.RedisError as error:
            print(f"Redis Connection Error: {error}")
            print("Retrying in 5 seconds...")
            time.sleep(5)

REDIS_CHANNEL = "DadeKavan-PD-X"