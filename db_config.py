import mysql.connector


# Function for database connection
def get_database_connection():
    # database connection details
    connection = mysql.connector.connect(
        host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user="jwJqwyKHtcLUWV1.root",
        password="vK0oJKQGkpeQzqAH",
        database="student_task_manager",
        port=4000,
    )
    return connection
