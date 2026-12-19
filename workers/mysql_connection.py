import os, time
import mysql.connector
from dotenv import load_dotenv
load_dotenv()

def connect_to_db():
    while True:
        try:
            mydb = mysql.connector.connect(
                user=os.getenv("MYSQL_USER"),
                password=os.getenv("MYSQL_PASSWORD"),
                host=os.getenv("MYSQL_HOST"),
                port=int(os.getenv("MYSQL_PORT")),
                database=os.getenv("MYSQL_DATABASE"),
                connection_timeout=5
            )

            print("Connected to MySQL successfully!")
            return mydb

        except mysql.connector.Error as error:
            print(f"MySQL Connection Error: {error}")
            print("Retrying in 5 seconds...")
            time.sleep(5)