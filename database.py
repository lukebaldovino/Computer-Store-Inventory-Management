import sqlite3
from datetime import datetime
from model import *

DATABASE_NAME = 'inventory_management.db'

def connect_db():
    """Returns a connection object configured to return results as dictionaries."""
    conn = sqlite3.connect(DATABASE_NAME)
    # This allows fetching results by column name (e.g., row['name'])
    conn.row_factory = sqlite3.Row 
    return conn

def create_tables():
    """Runs the SQL to create all necessary tables if they don't exist."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # 1. Products Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Products (
            product_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            manufacturer TEXT,
            model_number TEXT,
            unit_price REAL NOT NULL
        );
    """)

    # 2. Inventory Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Inventory (
            inventory_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL UNIQUE,
            quantity_on_hand INTEGER NOT NULL,
            reorder_point INTEGER DEFAULT 5,
            last_restock_date TEXT,
            FOREIGN KEY (product_id) REFERENCES Products(product_id) ON DELETE CASCADE
        );
    """)
    
    # ... Add CREATE TABLE SQL for Suppliers and Product_Suppliers here ...
        # 3. Suppliers Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Suppliers (
            supplier_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact_person TEXT,
            phone TEXT,
            email TEXT
        );
    """)
    #4. Product_Suppliers Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Product_Suppliers (
            product_id INTEGER NOT NULL,
            supplier_id INTEGER NOT NULL,
            supplier_price REAL,
            PRIMARY KEY (product_id, supplier_id),
            FOREIGN KEY (product_id) REFERENCES Products(product_id) ON DELETE CASCADE,
            FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE CASCADE
        );
    """)

    #Sales Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Sales (
            sale_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            sale_date TEXT NOT NULL,
            total_amount REAL NOT NULL,
            customer_name TEXT
    );""")

    #Sale_Item Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Sale_Items (
        detail_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity_sold INTEGER NOT NULL,
        selling_price REAL NOT NULL,
        FOREIGN KEY (sale_id) REFERENCES Sales(sale_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES Products(product_id)
    );""")

    conn.commit()
    conn.close()

# Run this once when your application starts
create_tables()


def insert_product(product: Product, quantity) -> int:
    """Inserts a new product and initializes its inventory record."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # 1. Insert into Products table
    try:    
        cursor.execute("""
            INSERT INTO Products (name, category, manufacturer, model_number, unit_price)
            VALUES (?, ?, ?, ?, ?)
        """, (product.name, product.category, product.manufacturer, product.model_number, product.unit_price))
        
        new_product_id = cursor.lastrowid   
            
        # 2. Initialize corresponding Inventory record 
        cursor.execute("""
            INSERT INTO Inventory (product_id, quantity_on_hand, reorder_point)
            VALUES (?, ?, 5) 
        """, (new_product_id, quantity))
    
        conn.commit()
        return new_product_id
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Database Error: Could not insert product. {e}")
    finally:
        conn.close()

def get_all_products_with_inventory():
    """Fetches all products combined with their stock information."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # Use an INNER JOIN to combine data from both tables
    cursor.execute("""
        SELECT 
            p.*, 
            i.quantity_on_hand, 
            i.reorder_point,
            i.last_restock_date
        FROM Products p
        INNER JOIN Inventory i ON p.product_id = i.product_id
        ORDER BY p.name
    """)
    
    # We return a list of dictionaries here, which can be easily used by the GUI
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

# ... Add update_product() and delete_product() here ...

def get_product_by_id(product_id: int) -> dict | None:
    """
    Fetches a single product and its inventory details by product_id.
    Returns a dictionary or None if not found.
    """
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            p.*, 
            i.quantity_on_hand, 
            i.reorder_point 
        FROM Products p
        INNER JOIN Inventory i ON p.product_id = i.product_id
        WHERE p.product_id = ?
    """, (product_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None

def update_inventory_stock(product_id, quantity_change, is_restock=True):
    """
    Updates the quantity_on_hand for a product.
    
    :param quantity_change: The number of units to add or subtract.
    :param is_restock: True to add stock (restock), False to subtract stock (sale).
    """
    conn = connect_db()
    cursor = conn.cursor()
    
    # Determine the calculation based on the action
    if is_restock:
        # For restock, use addition
        sql = "UPDATE Inventory SET quantity_on_hand = quantity_on_hand + ?, last_restock_date = DATE('now') WHERE product_id = ?"
    else:
        # For sale, use subtraction
        sql = "UPDATE Inventory SET quantity_on_hand = quantity_on_hand - ? WHERE product_id = ?"

    try:
        cursor.execute(sql, (quantity_change, product_id))
        
        if cursor.rowcount > 0:
            conn.commit()
            action = "Restocked" if is_restock else "Sold"
            print(f"{action} {quantity_change} units for Product ID {product_id}.")
        else:
            print(f"No inventory record found for Product ID {product_id}.")
            
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
    finally:
        conn.close()



def delete_inventory_record(product_id):
    """Deletes the inventory record for a specific product_id."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM Inventory WHERE product_id = ?", (product_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"Inventory record for Product ID {product_id} deleted successfully.")
        else:
            print(f"No inventory record found for Product ID {product_id}.")
            
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
    finally:
        conn.close()




def update_inventory_stock(product_id: int, quantity_change: int, is_restock: bool):
    """Adds or subtracts stock for a given product."""
    conn = connect_db()
    cursor = conn.cursor()
    
    if is_restock:
        # Addition and update restock date
        sql = "UPDATE Inventory SET quantity_on_hand = quantity_on_hand + ?, last_restock_date = ? WHERE product_id = ?"
        params = (quantity_change, datetime.now().strftime('%Y-%m-%d'), product_id)
    else:
        # Subtraction (sale)
        sql = "UPDATE Inventory SET quantity_on_hand = quantity_on_hand - ? WHERE product_id = ?"
        params = (quantity_change, product_id)
    
    try:
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Inventory update error: {e}")
        return False
    finally:
        conn.close()

def update_product(product_id: int, name: str, category: str, manufacturer: str, model_number: str, unit_price: float) -> bool:
    """Updates all fields of a product."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE Products
            SET name = ?, category = ?, manufacturer = ?, model_number = ?, unit_price = ?
            WHERE product_id = ?
        """, (name, category, manufacturer, model_number, unit_price, product_id))
        
        conn.commit()
        return cursor.rowcount > 0
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not update product ID {product_id}. {e}")
        return False
    finally:
        conn.close()

def delete_product(product_id: int) -> bool:
    """
    Deletes a product from the Products table. 
    The associated inventory record is automatically deleted via CASCADE.
    Returns True if the deletion was successful, False otherwise.
    """
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # Note: If you hadn't used ON DELETE CASCADE in your CREATE TABLE statement, 
        # you would need to manually run DELETE on the Inventory table first.
        cursor.execute("DELETE FROM Products WHERE product_id = ?", (product_id,))
        
        conn.commit()
        return cursor.rowcount > 0 # Returns True if a row was successfully deleted
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not delete product ID {product_id}. {e}")
        return False
        
    finally:
        conn.close()

def insert_supplier(supplier: Supplier) -> int:
    """Inserts a new supplier into the Suppliers table."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO Suppliers (name, contact_person, phone, email)
            VALUES (?, ?, ?, ?)
        """, (supplier.name, supplier.contact_person, supplier.phone, supplier.email))
        
        conn.commit()
        return cursor.lastrowid  # Return the new supplier ID
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not add supplier. {e}")
        return -1
        
    finally:
        conn.close()

def get_all_suppliers():
    """Fetches all suppliers."""
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM Suppliers ORDER BY name")
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def delete_supplier(supplier_id: int) -> bool:
    """Deletes a supplier from the Suppliers table."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM Suppliers WHERE supplier_id = ?", (supplier_id,))
        conn.commit()
        return cursor.rowcount > 0
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not delete supplier ID {supplier_id}. {e}")
        return False
        
    finally:
        conn.close()

def insert_product_supplier(product_id: int, supplier_id: int, cost_price: float) -> bool:
    """Links an existing product to an existing supplier with the defined cost price."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO Product_Suppliers (product_id, supplier_id, supplier_price)
            VALUES (?, ?, ?)
        """, (product_id, supplier_id, cost_price))
        
        conn.commit()
        return True
        
    except sqlite3.IntegrityError:
        # Handles case where the link already exists (due to the composite primary key)
        print(f"Link already exists between Product ID {product_id} and Supplier ID {supplier_id}.")
        return False
    except sqlite3.Error as e:
        print(f"Database Error: Could not link product and supplier. {e}")
        return False
    finally:
        conn.close()

def get_cost_details_for_product(product_id: int) -> list[dict]:
    """Retrieves all suppliers and their cost prices for a specific product."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # Uses a JOIN to fetch the supplier's name along with the cost price
    cursor.execute("""
        SELECT 
            ps.supplier_id, 
            ps.supplier_price, 
            s.name AS supplier_name
        FROM Product_Suppliers ps
        INNER JOIN Suppliers s ON ps.supplier_id = s.supplier_id
        WHERE ps.product_id = ?
        ORDER BY s.name
    """, (product_id,))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_all_product_costs() -> list[dict]:
    """Retrieves a list of ALL product-supplier-cost links for a general view."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # Joins all three tables to get full names for both entities AND their IDs
    cursor.execute("""
        SELECT 
            ps.product_id,
            ps.supplier_id,
            p.name AS product_name, 
            s.name AS supplier_name, 
            ps.supplier_price
        FROM Product_Suppliers ps
        JOIN Products p ON ps.product_id = p.product_id
        JOIN Suppliers s ON ps.supplier_id = s.supplier_id
        ORDER BY p.name, s.name
    """)
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def update_supplier_cost(product_id: int, supplier_id: int, new_cost_price: float) -> bool:
    """Updates the cost price for an existing product-supplier relationship."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE Product_Suppliers
            SET supplier_price = ?
            WHERE product_id = ? AND supplier_id = ?
        """, (new_cost_price, product_id, supplier_id))
        
        conn.commit()
        return cursor.rowcount > 0
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not update cost price. {e}")
        return False
    finally:
        conn.close()

def delete_product_supplier_link(product_id: int, supplier_id: int) -> bool:
    """Removes the relationship between a product and a supplier."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            DELETE FROM Product_Suppliers
            WHERE product_id = ? AND supplier_id = ?
        """, (product_id, supplier_id))
        
        conn.commit()
        return cursor.rowcount > 0
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not delete link. {e}")
        return False
    finally:
        conn.close()

def update_supplier(supplier_id: int, name: str, contact_person: str, phone: str, email: str) -> bool:
    """Updates an existing supplier's information."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE Suppliers
            SET name = ?, contact_person = ?, phone = ?, email = ?
            WHERE supplier_id = ?
        """, (name, contact_person, phone, email, supplier_id))
        
        conn.commit()
        return cursor.rowcount > 0
        
    except sqlite3.Error as e:
        print(f"Database Error: Could not update supplier ID {supplier_id}. {e}")
        return False
    finally:
        conn.close()

#Supplier and Supplier_Product functions
def insert_sale_transaction(customer_name: str, items_sold: list[dict], total_amount: float) -> int | None:
    """
    Records a complete sale transaction, inserts line items, and decrements inventory.
    The entire process is wrapped in a single database transaction.
    
    :param items_sold: List of dicts: [{'product_id': 1, 'qty': 2, 'price': 1599.99}, ...]
    :returns: The new sale_id if successful, or None if transaction failed.
    """
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # 1. Insert Sale Header (GETS THE NEW sale_id)
        sale_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("""
            INSERT INTO Sales (sale_date, total_amount, customer_name)
            VALUES (?, ?, ?)
        """, (sale_date, total_amount, customer_name))
        
        new_sale_id = cursor.lastrowid
        
        # 2. Process Items, Insert Line Items, and Decrement Stock
        for item in items_sold:
            product_id = item['product_id']
            quantity_sold = item['qty']
            selling_price = item['price']
            
            # --- Check Inventory Before Selling (Good practice) ---
            cursor.execute("SELECT quantity_on_hand FROM Inventory WHERE product_id = ?", (product_id,))
            current_stock = cursor.fetchone()
            if not current_stock or current_stock[0] < quantity_sold:
                raise ValueError(f"Insufficient stock for Product ID {product_id}. Available: {current_stock[0] if current_stock else 0}")

            # --- Insert Sale Line Item ---
            cursor.execute("""
                INSERT INTO Sale_Items (sale_id, product_id, quantity_sold, selling_price)
                VALUES (?, ?, ?, ?)
            """, (new_sale_id, product_id, quantity_sold, selling_price))
            
            # --- Decrement Inventory Stock ---
            cursor.execute("""
                UPDATE Inventory
                SET quantity_on_hand = quantity_on_hand - ?
                WHERE product_id = ?
            """, (quantity_sold, product_id))
            
        # 3. Commit: Finalize all inserts and updates
        conn.commit()
        return new_sale_id

    except ValueError as ve:
        print(f"Sale integrity error: {ve}")
        conn.rollback() # Undo everything if stock check fails
        return None
    except sqlite3.Error as e:
        print(f"Transaction Failed due to database error: {e}")
        conn.rollback() # Undo all changes if any step failed
        return None
        
    finally:
        conn.close()

def get_recent_sales(limit: int = 20) -> list[dict]:
    """Retrieves the most recent sales transactions."""
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT sale_id, sale_date, total_amount, customer_name
        FROM Sales
        ORDER BY sale_date DESC
        LIMIT ?
    """, (limit,))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_sale_line_items(sale_id: int) -> list[dict]:
    """Retrieves all products and details for a specific sale ID."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # Joins Sale_Items with Products to get the product name
    cursor.execute("""
        SELECT 
            si.quantity_sold, si.selling_price, 
            p.name AS product_name, p.manufacturer, p.unit_price
        FROM Sale_Items si
        JOIN Products p ON si.product_id = p.product_id
        WHERE si.sale_id = ?
    """, (sale_id,))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results