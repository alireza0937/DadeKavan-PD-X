from redis_connection import redis_client, REDIS_CHANNEL
from mysql_connection import mydb
import json
import json
from datetime import datetime, timezone

def save_data(data):
    cursor = mydb.cursor()

    try:
        query = """
            INSERT INTO RTDS (instrument_id, data, timestamp)
            VALUES (%s, %s, %s)
        """

        rows = []

        for item in data:
            timestamp = datetime.fromisoformat(item["timestamp"])
            timestamp = timestamp.astimezone(timezone.utc).replace(tzinfo=None)

            rows.append((
                item["instrument_id"],
                json.dumps(item, ensure_ascii=False),
                timestamp
            ))

        cursor.executemany(query, rows)

        mydb.commit()
        print(f"{len(rows)} records saved successfully")

    except Exception as error:
        mydb.rollback()
        print("Database Error:", error)

    finally:
        cursor.close()


def sub_data():
    pub = redis_client.pubsub()
    pub.subscribe(REDIS_CHANNEL)
    print("Listening to channel:")
    for message in pub.listen():
        if message['type'] == "message":
            raw_data = message['data']
        
            data = json.loads(raw_data)
            save_data(data)
            print("DONE!")
            
            
while True:   
    sub_data()
    
    


