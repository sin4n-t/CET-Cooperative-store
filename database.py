def insert(data):
    import mysql.connector
    connection = mysql.connector.connect(host="localhost",user="root",password="1234",database="users")
    cursor = connection.cursor()
    cursor.execute("INSERT INTO data VALUES (%s, %s,%s, %s,%s)",data)
    connection.commit()

def read():
    import mysql.connector
    connection = mysql.connector.connect(host="localhost",user="root",password="1234",database="users")
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM data")
    rows = cursor.fetchall()
    return(rows)

def update(email,password):
    import mysql.connector
    connection = mysql.connector.connect(host="localhost",user="root",password="1234",database="users")
    cursor = connection.cursor()
    cursor.execute("update data set password = %s where email= %s ",(password,email))
    connection.commit()

