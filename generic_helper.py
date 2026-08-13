import re 

def extract_session_id(session_str: str):
    match = re.search(r"/Session/(.*?)/context/", session_str)
    if match:
        extracted_str = match.group(1)
        return extracted_str
    return ""

def get_str_from_food_dict(food_dict: dict):
    return ', '.join([f'{quantity} {food_item}' for food_item, quantity in food_dict.items()])

