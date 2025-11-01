import psycopg2

conn = psycopg2.connect(dbname="restaurant_course", user="postgres",  host="127.127.126.56", port="5432")
print("подкллючено")
conn.autocommit = True

