import json, time, requests
from redis_connection import redis_client, REDIS_CHANNEL
from get_data import fetch_market_data

def publish_data(data):
    try:
        redis_client.publish(channel=REDIS_CHANNEL, message=json.dumps(data, ensure_ascii=False))
    except:
        print("Can not connect to redis!")

    
    
def main():
    while True:
        start = time.monotonic()

        try:
            market_data = fetch_market_data()

            print("Selected records:", len(market_data))
                
            if market_data:
                publish_data(market_data)

        except requests.RequestException as error:
            print("API Error:", error)

        except (KeyError, ValueError) as error:
            print("Data Error:", error)

        elapsed = time.monotonic() - start
        time.sleep(max(0, 0.350 - elapsed))


if __name__ == "__main__":
    main()
  
        
