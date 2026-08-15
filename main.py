from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from db_helper import * 
from generic_helper import *


app = FastAPI()
inprogress_orders = {}
@app.post('/')
async def handle_request(request: Request):
    payload = await request.json()
    intent = payload['queryResult']['intent']['displayName'] 
    parameters = payload['queryResult']['parameters']
    outputcontext = payload['queryResult']['outputContexts']
    session_id = extract_session_id(outputcontext[0]['name'])
    intent_handler_dict = {
        'order.add-context: ongoing-order': add_to_order,
        'order.remove-context: ongoing-order': remove_from_order,
        'order-complete-context: ongoing-order': complete_order,
        'track.order-context:ongoing-tracking': track_order
    }
    return intent_handler_dict[intent](parameters, session_id)

def complete_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders:
        fulfillment_text = "I'm having a trouble finding your order. Sorry! Can you place a new order please?"
    
    else:
        order = inprogress_orders[session_id]
        order_id = save_order_to_db(order)
        if order_id == -1:
             fulfillment_text = "Sorry, I couldn't process your order due to a backend error. " \
                               "Please place a new order again"
        else:
            order_total_price = get_total_price(order_id)
            fulfillment_text = f"Awesome. We have placed your order. " \
                           f"Here is your order id # {order_id}. " \
                           f"Your order total is {order_total_price} which you can pay at the time of delivery!"
            
            del inprogress_orders[session_id]
        
        return JSONResponse(content={
            'fulfillmentText': fulfillment_text
        })


def save_order_to_db(food_items: dict):
    next_order_id = get_next_order_id()
    rcode = insert_order_item(food_items, next_order_id)
    if rcode == -1:
        return -1
    insert_order_tracking(next_order_id, 'In progress')
    return next_order_id    

def add_to_order(parameters: dict, session_id: int):
    food_items = parameters['food-item']
    quantities = [int(x) for x in parameters['number']]
    # ensure use will determine quantity of food-item
    if len(food_items) != len(quantities):
        fulfillment_text = "Sorry I didn't understand. Can you please specify food items and quantities clearly"
    
    else:
        # create new order dict
        new_food_dict = dict(zip(food_items, quantities))
        # check weather use want to add new food-item to his existed order or he create new order
        if session_id in inprogress_orders.keys():
            current_food_dict = inprogress_orders[session_id]
            for key, value in new_food_dict.items():
                if key in current_food_dict:
                    current_food_dict[key]+=value
                else:
                    current_food_dict.update({key: value})
        # use make new order
        else:
            inprogress_orders[session_id] = new_food_dict
        
        order_str = get_str_from_food_dict(inprogress_orders[session_id])
        fulfillment_text = f'So far you have {order_str}. Do you need Anything else?'
    
    return JSONResponse(content={
        'fulfillmentText': fulfillment_text
    })


def track_order(parameters: dict, session_id=None):
    
    order_id = int(parameters['number'])
    status = get_order_status(order_id)
    
    if not status== None:
        fulfillment_text = f'The order status for order id {order_id} is {status}'    
    else :
        fulfillment_text = f'No order found with order id {order_id}'
    
    return JSONResponse(content={'fulfillmentText':fulfillment_text})

def remove_from_order(parameters: dict, session_id: int):
    if session_id not in inprogress_orders:
        fulfillment_text = "I'm having a trouble finding your order. Sorry! Can you place a new order please?"
    else:
        food_items = parameters['food-item']
        current_order = inprogress_orders[session_id]
        removed_items= []
        no_such_items = []
        for item in food_items:
            if item not in current_order:
                no_such_items.append(item)
            else:
                removed_items.append(item)
                del current_order[item]
        fulfillment_text = ''
        if len(removed_items) > 0:
            fulfillment_text += f"Removed: {', '.join(removed_items)} from your order\n"
        if len(no_such_items) > 0:
            fulfillment_text += f"Your current order doesn't have {', '.join(no_such_items)}\n"
        
        if len(current_order.keys()) ==0:
            fulfillment_text += " Your order is empty!"
        
        else:
            order_str = get_str_from_food_dict(current_order)
            fulfillment_text += f" Here are what are left from your order: {order_str}"
    
    return JSONResponse(content={
        'fulfillmentText': fulfillment_text
    })