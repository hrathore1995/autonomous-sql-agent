import psycopg2

def execute_sql(query: str):
    """Executes a SQL query against our local Postgres database and returns the result or the error."""
    try:
        # Connect to the local Docker database
        conn = psycopg2.connect(
            dbname="ecommerce_db",
            user="admin",
            password="password123",
            host="localhost",
            port="5432"
        )
        cursor = conn.cursor()
        cursor.execute(query)
        
        # If it's a SELECT query, fetch the results
        if query.strip().upper().startswith("SELECT"):
            results = cursor.fetchall()
            conn.commit()
            cursor.close()
            conn.close()
            return {"status": "success", "data": results}
        else:
            conn.commit()
            cursor.close()
            conn.close()
            return {"status": "success", "data": "Query executed successfully."}
            
    except Exception as e:
        # If the SQL is bad, we catch the error here and return it!
        return {"status": "error", "message": str(e)}

def get_database_schema():
    return """
    Table: customers (customer_id, customer_unique_id, customer_zip_code_prefix, customer_city, customer_state)
    Table: orders (order_id, customer_id, order_status, order_purchase_timestamp, order_approved_at, order_delivered_carrier_date, order_delivered_customer_date, order_estimated_delivery_date)
    Table: products (product_id, product_category_name, product_name_length, product_description_length, product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm)
    Table: order_items (order_id, order_item_id, product_id, seller_id, shipping_limit_date, price, freight_value)
    """