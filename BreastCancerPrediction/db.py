import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sr1k@nt124#",
        database="breast_cancer_app"
    )
