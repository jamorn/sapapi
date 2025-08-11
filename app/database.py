import pyodbc
from app.config import settings
from typing import Generator

def get_db_connection() -> Generator[pyodbc.Connection, None, None]:
    """Get database connection with automatic cleanup"""
    try:
        connection = pyodbc.connect(settings.database_url)
        yield connection
    finally:
        connection.close()

def execute_query(query: str, params: tuple = None) -> list:
    """Execute SQL query and return results"""
    with pyodbc.connect(settings.database_url) as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        # Get column names
        columns = [column[0] for column in cursor.description]
        
        # Fetch all rows and convert to dict
        rows = cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]
