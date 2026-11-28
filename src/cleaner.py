from loaders import load_all

Allowed_statuses = {
    "order_status": ["Pending", "Shipped", "Delivered", "Cancelled"],
    "payment_status": ["Succeeded", "Pending", "Failed"],
    "shipment_status": ["Dispatched", "In Transit", "Delivery Attempt Failed", "Delivered"],
    "refund_status": ["Pending", "Processing", "Completed", "Rejected"],
}

def clean_status(value , allowed):
    if value is None or value.strip() == "":
        return {
            "original" : value,
           "clean" : None,
           "flag" : f"Missing status Value"
        }


    tidy = value.strip().lower()

    for status in allowed:
        if tidy == status.lower():
            return { 
                 "original": value,
                "clean": status,
                "flag": None,
            }  
    return {
        "original": value, 
        "clean": None, 
        "flag": f"invalid status: '{value}'"
    }

def clean_status_column(rows, id_column, status_column, allowed):
    results = []

    for row in rows:
        status_value = row.get(status_column, "")
        checked = clean_status(status_value ,allowed)

        entry = {
            "record_id" : row[id_column],
            "column" : status_column,
            "original": checked["original"],
            "clean" : checked["clean"],
            "flag" : checked["flag"] 
        }           
        results.append(entry)
    return results

#  this function checks the id for blanks or duplicate 
def check_ids(rows, id_column):
    flags = []
    first_seen = {}

    for index, row in enumerate(rows):
        line_number = index + 2
        id_value = row.get(id_column)

        if id_value is None or id_value.strip() == "":
            flags.append({"line": line_number, "id": id_value, "flag": "missing id"})
            continue
        tidy = id_value.strip()

        if tidy in first_seen:
            flags.append({"line" : line_number , "id" : tidy , "flag" : f"duplicate id (first seen on line {first_seen[tidy]})"})
        else:
            first_seen[tidy] = line_number

    return flags

# this function is for checking the amounts converting string to numbers and also flaging the text 
def clean_amount(value):
    if value is None or value.strip()== "":
        return {
            "original" : value,
            "clean" : None,
            "flag" : "Missing Value",
        }
    try:
        float_tidy = float(value.strip())
    except ValueError:
        return {
            "original" : value,
            "clean" : None,
            "flag" : "Not a number"
        }

    
    if value == 0 or value <=0:
        return f"The number must be positive"
    else :
        return{
            "original" : value,
            "clean" : float_tidy,
            "flag" : None,
        }

if __name__ == "__main__":
       test_values = [
        "100.50",      
        "  42  ",     
        "-15.75",      
        None,          
        "",            
        "   ",         
        "abc",         
        "$50.00",      
]

for val in test_values:
    print(f"Input: {repr(val):10} -> Output: {clean_amount(val)}")

# if __name__ == "__main__":
#     rows = [
#     {"payment_id": "PAY-1"},
#     {"payment_id": "PAY-2"},
#     {"payment_id": "PAY-1 "},    # note the trailing space
#     {"payment_id": ""},

#     ]
#     print(check_ids(rows, "payment_id"))
#     data = load_all("data")
#     print(check_ids(data["payments"]["rows"], "payment_id"))