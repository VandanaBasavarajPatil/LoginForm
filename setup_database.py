import pymysql
from pymysql.constants import CLIENT

def create_database():
    # Try different common MySQL root passwords
    passwords_to_try = ['', 'password', 'root', 'admin', '123456']
    
    for password in passwords_to_try:
        try:
            print(f"Trying to connect with password: {'(empty)' if password == '' else password}")
            
            # Connect to MySQL server
            connection = pymysql.connect(
                host='localhost',
                user='root',
                password=password,
                charset='utf8mb4',
                client_flag=CLIENT.MULTI_STATEMENTS
            )
            
            cursor = connection.cursor()
            
            # Create database
            cursor.execute("CREATE DATABASE IF NOT EXISTS skill_gap_db")
            print("Database 'skill_gap_db' created successfully!")
            
            # Use the database
            cursor.execute("USE skill_gap_db")
            
            # Create users table
            users_table = """
            CREATE TABLE IF NOT EXISTS user (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                career_goal VARCHAR(200) NOT NULL,
                skills TEXT,
                resume_skills TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
            cursor.execute(users_table)
            print("Table 'user' created successfully!")
            
            # Create job_roles table
            job_roles_table = """
            CREATE TABLE IF NOT EXISTS job_role (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(100) NOT NULL,
                description TEXT NOT NULL,
                required_skills TEXT,
                category VARCHAR(50) NOT NULL
            )
            """
            cursor.execute(job_roles_table)
            print("Table 'job_role' created successfully!")
            
            connection.commit()
            cursor.close()
            connection.close()
            
            print(f"Database setup completed successfully with password: {'(empty)' if password == '' else password}")
            print(f"Please update app.py with this password: {password}")
            return password
            
        except Exception as e:
            print(f"Failed with password '{password}': {e}")
            continue
    
    print("Could not connect with any common password. Please check your MySQL installation.")
    return None

if __name__ == "__main__":
    create_database() 