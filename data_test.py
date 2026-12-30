
import mysql.connector

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="GOPII@2601",
        database="inventory_waste_db"
    )

    if connection.is_connected():
        print("MySQL Database Connected Successfully!")

    connection.close()

except mysql.connector.Error as error:
    print("Database Connection Failed:", error)
