from mysql.connector import connect
cnx = connect(  # create conection between python program and MySQL database
    host='localhost',
    user='root',
    password='121234345656',
    database='abu_khaled'
)

def get_order_status(order_id: int):
    cursor = cnx.cursor()  # SQL command executer 
    # A cursor is the object you use to send SQL queries to MySQL querie to MySQL and retrieve results
    query = ('SELECT status FROM order_tracking WHERE order_id = %s')
    query = ('SELECT status FROM order_tracking WHERE order_id = %s')
    cursor.execute(query, (order_id,))
    result = cursor.fetchone()
    cursor.close()# close cursor 
    if result:
        return result[0]
    else:
        return None
        