from redis_connection import connect_to_redis, REDIS_CHANNEL
from mysql_connection import connect_to_db
import json
from datetime import datetime, timezone

def save_data(data, mydb):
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
    conn = connect_to_redis()
    mydb = connect_to_db()
    pub = conn.pubsub()
    pub.subscribe(REDIS_CHANNEL)
    print(f"Listening to {REDIS_CHANNEL} channel:")
    for message in pub.listen():
        if message['type'] == "message":
            raw_data = message['data']
            try:
                data = json.loads(raw_data)
                save_data(data, mydb)
            except:
                print("Invalid data format!")
            
            
sub_data()
    
    


