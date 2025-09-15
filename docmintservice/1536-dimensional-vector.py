import psycopg2
from pgvector.psycopg2 import register_vector

# Example 1536-dim vector
embedding = [0.1] * 1536

conn = psycopg2.connect("dbname=docmint user=postgres password=ramesh")
register_vector(conn)
cur = conn.cursor()

cur.execute(
    "INSERT INTO documents (content, embedding) VALUES (%s, %s)",
    ('Hello world', embedding)
)

conn.commit()
cur.close()
conn.close()
