from sql_connection import get_sql_connection

def create_users_table(connection):
    cursor = connection.cursor()
    query = """
    CREATE TABLE IF NOT EXISTS users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    cursor.execute(query)
    connection.commit()

def get_user_by_username(connection, username):
    cursor = connection.cursor()
    query = "SELECT user_id, username, password_hash FROM users WHERE username = %s"
    cursor.execute(query, (username,))
    result = cursor.fetchone()
    cursor.close()
    return result

def create_user(connection, username, password_hash):
    cursor = connection.cursor()
    query = "INSERT INTO users (username, password_hash) VALUES (%s, %s)"
    cursor.execute(query, (username, password_hash))
    connection.commit()
    user_id = cursor.lastrowid
    cursor.close()
    return user_id

if __name__ == '__main__':
    connection = get_sql_connection()
    create_users_table(connection)
    print("Users table created successfully")