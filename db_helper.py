import mysql
from mysql.connector import connect
cnx = connect(  # create conection between python program and MySQL database
    host='localhost',
    user='root',
    password='121234345656',
    database='abu_khaled'
)

def insert_order_item(order_items: dict, order_id):
    try:
        cursor = cnx.cursor()
        for food_item, quantity in order_items.items():
            cursor.callproc('insert_order_item', [food_item, quantity, order_id])
        cnx.commit()
        cursor.close()
        return 1

    except mysql.connector.Error as e:
        print(f'Error in inserting new item: {e}')
        cnx.rollback()
        return -1
    
    except Exception as e:
        print(f"An error occured: {e}")
        cnx.rollback()
        return -1


def get_total_price(order_id):
    cursor = cnx.cursor()
    query = 'SELECT get_order_total_sum(%s)'
    cursor.execute(query, (order_id,))
    result = cursor.fetchone()[0]
    cursor.close()
    return result

def insert_order_tracking(order_id:int, status: str):
    cursor = cnx.cursor()
    query = "INSERT INTO order_tracking (order_id, status) VALUES (%s, %s)"
    cursor.execute(query, (order_id, status))
    cnx.commit()
    cursor.close()

def get_next_order_id():
    cursor = cnx.cursor()
    query = 'SELECT max(order_id) FROM orders'
    cursor.execute(query)
    mx_order_id = cursor.fetchone()[0]
    cursor.close()
    if mx_order_id is None:
        return 1
    else:
        return mx_order_id+1

def get_order_status(order_id: int):
    cursor = cnx.cursor()  # SQL command executer 
    # A cursor is the object you use to send SQL queries to MySQL querie to MySQL and retrieve results
    query = ('SELECT status FROM order_tracking WHERE order_id = %s')
    cursor.execute(query, (order_id,))
    result = cursor.fetchone()
    cursor.close()# close cursor 
    if result:
        return result[0]
    else:
        return None
