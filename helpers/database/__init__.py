import psycopg2
from flask import g
from datetime import date, datetime
from decimal import Decimal

from helpers.application import app

DATABASE = "censoescolar.db"

def get_conn():
    conn = getattr(g, '_database', None)
    if conn is None:
        conn = g._database = psycopg2.connect(
            dbname="flaskapp_db",
            user="admin",
            password="admin123",
            host="localhost",
            port="5432"
        )

    return conn

def make_dicts(cursor, row):
    return dict((cursor.description[idx][0], value)
        for idx, value in enumerate(row))

def convert_value(value):
    
    if value is None:
        return None
    elif isinstance(value, datetime):
        return value.isoformat()
    elif isinstance(value, date):
        return value.isoformat()
    elif isinstance(value, Decimal):
        return float(value)
    else:
        return value
    
def row_to_dict(cursor, row):
    """Converte uma única linha do resultado em dicionário"""
    if row is None:
        return None
    columns = [desc[0] for desc in cursor.description]
    values = [convert_value(v) for v in row]
    return dict(zip(columns, values))

def rows_to_dict(cursor, rows):
    """Converte múltiplas linhas do resultado em lista de dicionários"""
    if rows is None:
        return []
    columns = [desc[0] for desc in cursor.description]
    result = []
    for row in rows:
        values = [convert_value(v) for v in row]
        result.append(dict(zip(columns, values)))
    return result

@app.teardown_appcontext
def close_connection(exception):
    conn = getattr(g, '_database', None)
    if conn is not None:
        conn.close()