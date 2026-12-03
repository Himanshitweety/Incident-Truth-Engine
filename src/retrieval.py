from loaders import load_all

def get_orders_records(data, order_id):
    result = {}

    for source_name , source in data.items():
        rows = source["rows"]
        matching_rows = [row for row in rows if (row.get("order_id") or "").strip() == order_id]
        result[source_name] = {"rows" : matching_rows,
                               "problems" : source["problems"],}

    return result
if __name__ == "__main__":
    print(get_orders_records(load_all("data"), "ORD-1001"))
    print(get_orders_records(load_all("data"), "ORD-9999"))
