import customtkinter as ctk
from database import *
from model import *

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Decagon Computers Inventory Management")
        self.geometry("1000x600")
        ctk.set_appearance_mode("System")  
        ctk.set_default_color_theme("green")

        # Configure Grid (1 column, 1 row for main frame)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Initialize UI components
        self.create_widgets()

    def create_widgets(self):
        # Placeholder for the main navigation/view
        
        self.tab_view = ctk.CTkTabview(self, width=950, height=550)
        self.tab_view.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        # Create tabs
        self.tab_view.add("Products")
        self.tab_view.add("Inventory Status")
        self.tab_view.add("Suppliers")
        self.tab_view.add("Sales")
        
        # Load specific UI components into tabs
        self.setup_products_tab()
        self.setup_sales_tab()      
        self.setup_inventory_tab()
        self.setup_suppliers_tab()

    def setup_products_tab(self):
        tab = self.tab_view.tab("Products")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        self.product_manager = ProductManager(tab, inventory_manager=None) 
    
    def setup_inventory_tab(self):  
        tab = self.tab_view.tab("Inventory Status")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        self.inventory_manager = InventoryStatusManager(tab, self.product_manager, sales_manager=None)
        self.product_manager.inventory_manager = self.inventory_manager
        # Set the sales_manager reference after it's created
        if hasattr(self, 'sales_manager'):
            self.inventory_manager.sales_manager = self.sales_manager
    
    def setup_suppliers_tab(self):  
        tab = self.tab_view.tab("Suppliers")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        self.supplier_manager = SupplierManager(tab, product_manager=self.product_manager)
        self.product_manager.supplier_manager = self.supplier_manager

    def setup_sales_tab(self):
        tab = self.tab_view.tab("Sales")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        self.sales_manager = SalesManager(tab)
    


class ProductManager(ctk.CTkFrame):
    def __init__(self, master, inventory_manager=None, supplier_manager=None):
        super().__init__(master)
        self.inventory_manager = inventory_manager
        self.supplier_manager = supplier_manager
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # --- 1. Input/Action Frame ---
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.input_frame.grid_columnconfigure((0, 1), weight=1)

        # Example Input Field: Product Name
        self.name_label = ctk.CTkLabel(self.input_frame, text="Product Name:")
        self.name_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.name_entry = ctk.CTkEntry(self.input_frame, placeholder_text="RTX 4090")
        self.name_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        # Category
        self.category_label = ctk.CTkLabel(self.input_frame, text="Category:")
        self.category_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.category_entry = ctk.CTkEntry(self.input_frame, placeholder_text="GPU / CPU / Storage")
        self.category_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        # Manufacturer
        self.mfg_label = ctk.CTkLabel(self.input_frame, text="Manufacturer:")
        self.mfg_label.grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.mfg_entry = ctk.CTkEntry(self.input_frame, placeholder_text="NVIDIA / AMD / Intel")
        self.mfg_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        # Model Number
        self.model_label = ctk.CTkLabel(self.input_frame, text="Model Number:")
        self.model_label.grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.model_entry = ctk.CTkEntry(self.input_frame, placeholder_text="RTX-4090-ABC")
        self.model_entry.grid(row=3, column=1, padx=10, pady=5, sticky="ew")

        # Input Field: Unit Price
        self.price_label = ctk.CTkLabel(self.input_frame, text="Unit Price:")
        self.price_label.grid(row=4, column=0, padx=10, pady=5, sticky="w")  
        self.price_entry = ctk.CTkEntry(self.input_frame, placeholder_text="1599.99")
        self.price_entry.grid(row=4, column=1, padx=10, pady=5, sticky="ew")  

        # Quantity
        self.quantity_label = ctk.CTkLabel(self.input_frame, text="Quantity:")
        self.quantity_label.grid(row=5, column=0, padx=10, pady=5, sticky="w")  
        self.quantity_entry = ctk.CTkEntry(self.input_frame, placeholder_text="20")
        self.quantity_entry.grid(row=5, column=1, padx=10, pady=5, sticky="ew") 

        # Action Button - Only Add Product now
        self.add_button = ctk.CTkButton(self.input_frame, text="➕ Add Product", command=self.add_product_command)
        self.add_button.grid(row=6, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        # --- 2. Display Frame (The List) ---
        self.display_frame = ctk.CTkFrame(self)
        self.display_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.display_frame.grid_columnconfigure(0, weight=1)
        self.display_frame.grid_rowconfigure(0, weight=1)

        # Create the Scrollable Frame to hold the product rows
        self.list_scroll_frame = ctk.CTkScrollableFrame(self.display_frame, label_text="Product Inventory List")
        self.list_scroll_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        
        # Configure columns for the product list
        self.list_scroll_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        # Initial data load
        self.load_products()

    # --- 3. Command Functions ---

    def add_product_command(self):
        try:
            price = float(self.price_entry.get())
        except ValueError:
            print("Invalid price")
            return
        try:
            quantity = int(self.quantity_entry.get())
        except ValueError:
            print("Invalid quantity")
            return
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        manufacturer = self.mfg_entry.get().strip()
        model_number = self.model_entry.get().strip()

        insert_product(Product(
            name=name or "Unnamed",
            category=category or "Unknown",
            manufacturer=manufacturer or "Unknown",
            model_number=model_number or "N/A",
            unit_price=price
        ), quantity)
        
        # Clear the form
        self.name_entry.delete(0, ctk.END)
        self.category_entry.delete(0, ctk.END)
        self.mfg_entry.delete(0, ctk.END)
        self.model_entry.delete(0, ctk.END)
        self.price_entry.delete(0, ctk.END)
        self.quantity_entry.delete(0, ctk.END)

        self.load_products()

        # Refresh inventory tab if it exists
        if self.inventory_manager:
            self.inventory_manager.load_inventory_list()
        
        if self.supplier_manager:
            self.supplier_manager.load_dropdowns()

    def open_update_window(self, product):
        """Opens a popup window to update product details"""
        # Create popup window
        update_window = ctk.CTkToplevel(self)
        update_window.title(f"Update Product - {product['name']}")
        update_window.geometry("400x400")
        update_window.grab_set()  # Make window modal
        
        # Configure grid
        update_window.grid_columnconfigure(1, weight=1)
        
        # Product Name
        ctk.CTkLabel(update_window, text="Product Name:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        name_entry = ctk.CTkEntry(update_window)
        name_entry.insert(0, product['name'])
        name_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        # Category
        ctk.CTkLabel(update_window, text="Category:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        category_entry = ctk.CTkEntry(update_window)
        category_entry.insert(0, product['category'])
        category_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        # Manufacturer
        ctk.CTkLabel(update_window, text="Manufacturer:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        mfg_entry = ctk.CTkEntry(update_window)
        mfg_entry.insert(0, product['manufacturer'])
        mfg_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")
        
        # Model Number
        ctk.CTkLabel(update_window, text="Model Number:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        model_entry = ctk.CTkEntry(update_window)
        model_entry.insert(0, product['model_number'])
        model_entry.grid(row=3, column=1, padx=10, pady=10, sticky="ew")
        
        # Unit Price
        ctk.CTkLabel(update_window, text="Unit Price:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        price_entry = ctk.CTkEntry(update_window)
        price_entry.insert(0, str(product['unit_price']))
        price_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")
        
        
        def save_updates():
            try:
                new_name = name_entry.get().strip()
                new_category = category_entry.get().strip()
                new_manufacturer = mfg_entry.get().strip()
                new_model = model_entry.get().strip()
                new_price = float(price_entry.get())
                
                # Update product in database
                success = update_product(
                    product['product_id'],
                    new_name or "Unnamed",
                    new_category or "Unknown",
                    new_manufacturer or "Unknown",
                    new_model or "N/A",
                    new_price
                )
                
                if success:
                    print(f"Product ID {product['product_id']} updated successfully.")
                    self.load_products()
                    # Refresh inventory tab if it exists
                    if self.inventory_manager:
                        self.inventory_manager.load_inventory_list()
                    update_window.destroy()
                    
            except ValueError:
                print("Error: Invalid price or quantity value.")
        
        # Buttons
        button_frame = ctk.CTkFrame(update_window)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20, sticky="ew")
        button_frame.grid_columnconfigure((0, 1), weight=1)
        
        save_btn = ctk.CTkButton(button_frame, text="💾 Save", command=save_updates)
        save_btn.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        cancel_btn = ctk.CTkButton(button_frame, text="❌ Cancel", command=update_window.destroy)
        cancel_btn.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

    def delete_product_command(self, product_id):
        """Calls the database DELETE function and refreshes the list."""
        delete_inventory_record(product_id)
        delete_product(product_id)
        
        # Refresh the display to show the removal
        self.load_products()

        if self.inventory_manager:
            self.inventory_manager.load_inventory_list()
    
        if self.supplier_manager:
            self.supplier_manager.load_dropdowns()

        if self.inventory_manager:
            self.inventory_manager.load_inventory_list()

    def load_products(self):
        """Fetches all products and generates dynamic list widgets in the scrollable frame."""
        all_products = get_all_products_with_inventory()

        # --- Clear existing widgets ---
        for widget in self.list_scroll_frame.winfo_children():
            widget.destroy()

        # --- Create Header Row ---
        ctk.CTkLabel(self.list_scroll_frame, text="ID", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Manufacturer", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Product Name", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Model Number", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Price", font=ctk.CTkFont(weight="bold")).grid(row=0, column=4, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Quantity", font=ctk.CTkFont(weight="bold")).grid(row=0, column=5, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Actions", font=ctk.CTkFont(weight="bold")).grid(row=0, column=6, padx=10, pady=5, sticky="w")

        # --- Populate List with Data ---
        for index, product in enumerate(all_products):
            row = index + 1
            product_id = product['product_id']
            
            # ID Label
            ctk.CTkLabel(self.list_scroll_frame, text=str(product_id)).grid(row=row, column=0, padx=10, pady=5, sticky="w")

            # Manufacturer Label
            ctk.CTkLabel(self.list_scroll_frame, text=product['manufacturer']).grid(row=row, column=1, padx=10, pady=5, sticky="w")

            # Name Label
            ctk.CTkLabel(self.list_scroll_frame, text=product['name']).grid(row=row, column=2, padx=10, pady=5, sticky="w")

            # Model Number Label
            ctk.CTkLabel(self.list_scroll_frame, text=product['model_number']).grid(row=row, column=3, padx=10, pady=5, sticky="w")
            
            # Price Label
            ctk.CTkLabel(self.list_scroll_frame, text=f"₱{product['unit_price']:.2f}").grid(row=row, column=4, padx=10, pady=5, sticky="w")

            # Quantity Label
            ctk.CTkLabel(self.list_scroll_frame, text=str(product['quantity_on_hand'])).grid(row=row, column=5, padx=10, pady=5, sticky="w")

            # Actions Frame to hold both buttons
            actions_frame = ctk.CTkFrame(self.list_scroll_frame, fg_color="transparent")
            actions_frame.grid(row=row, column=6, padx=10, pady=5, sticky="w")
            
            # Update Button
            update_btn = ctk.CTkButton(
                actions_frame, 
                text="✏️ Update", 
                width=80, 
                command=lambda p=product: self.open_update_window(p)
            )
            update_btn.grid(row=0, column=0, padx=2)
            
            # Delete Button
            delete_btn = ctk.CTkButton(
                actions_frame, 
                text="❌ Delete", 
                width=80, 
                command=lambda pid=product_id: self.delete_product_command(pid)
            )
            delete_btn.grid(row=0, column=1, padx=2)

        print(f"Loaded {len(all_products)} products into the list view.")

class InventoryStatusManager(ctk.CTkFrame):
    def __init__(self, master, product_manager: ProductManager = None, sales_manager = None):
        super().__init__(master)
        self.product_manager = product_manager
        self.sales_manager = sales_manager  
        self.grid(row=0, column=0, sticky="nsew")  
        self.grid_columnconfigure(0, weight=3) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)

        self.current_cart_items = []  # Track items in cart

        self.setup_display_list()
        self.setup_action_frame()
        self.load_inventory_list() # Initial load

    def setup_display_list(self):
        # Frame to hold the scrollable list of all products and their stock
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        self.scrollable_list = ctk.CTkScrollableFrame(self.list_frame, label_text="Current Inventory Status")
        self.scrollable_list.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.scrollable_list.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

    def setup_action_frame(self):
        # Frame to hold the cart-based sales and restocks
        self.action_frame = ctk.CTkFrame(self)
        self.action_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.action_frame.grid_columnconfigure(0, weight=1)
        self.action_frame.grid_rowconfigure(6, weight=1)

        # --- Sales Input Section with Cart ---
        ctk.CTkLabel(self.action_frame, text="SELL ITEM", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(self.action_frame, text="Product ID:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.sale_id_entry = ctk.CTkEntry(self.action_frame, width=120)
        self.sale_id_entry.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        ctk.CTkLabel(self.action_frame, text="Quantity:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.sale_qty_entry = ctk.CTkEntry(self.action_frame, width=120)
        self.sale_qty_entry.grid(row=2, column=1, padx=5, pady=2, sticky="ew")

        # Add to Cart Button
        self.add_to_cart_btn = ctk.CTkButton(self.action_frame, text="🛒 Add to Cart", command=self.add_item_to_cart)
        self.add_to_cart_btn.grid(row=3, column=0, columnspan=2, pady=(5, 10), sticky="ew")

        # Cart Display Frame
        ctk.CTkLabel(self.action_frame, text="SHOPPING CART", font=ctk.CTkFont(weight="bold", size=11)).grid(row=4, column=0, columnspan=2, pady=(10, 5), sticky="ew")
        self.cart_frame = ctk.CTkScrollableFrame(self.action_frame, label_text="Items in Cart")
        self.cart_frame.grid(row=6, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        self.cart_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Total Amount Label
        self.total_label = ctk.CTkLabel(self.action_frame, text="TOTAL: ₱0.00", font=ctk.CTkFont(size=12, weight="bold"))
        self.total_label.grid(row=7, column=0, columnspan=2, padx=10, pady=5, sticky="e")

        # Customer Name
        ctk.CTkLabel(self.action_frame, text="Customer Name:").grid(row=8, column=0, padx=5, pady=2, sticky="w")
        self.customer_entry = ctk.CTkEntry(self.action_frame, width=120, placeholder_text="Optional")
        self.customer_entry.grid(row=8, column=1, padx=5, pady=2, sticky="ew")

        # Complete Sale Button
        self.complete_sale_btn = ctk.CTkButton(self.action_frame, text="✅ Complete Sale", command=self.handle_complete_sale)
        self.complete_sale_btn.grid(row=9, column=0, columnspan=2, pady=(5, 20), sticky="ew")
        
        # --- Restock Input Section ---
        ctk.CTkLabel(self.action_frame, text="RESTOCK ITEM", font=ctk.CTkFont(weight="bold")).grid(row=10, column=0, columnspan=2, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(self.action_frame, text="Product ID:").grid(row=11, column=0, padx=5, pady=2, sticky="w")
        self.restock_id_entry = ctk.CTkEntry(self.action_frame, width=120)
        self.restock_id_entry.grid(row=11, column=1, padx=5, pady=2, sticky="ew")

        ctk.CTkLabel(self.action_frame, text="Quantity:").grid(row=12, column=0, padx=5, pady=2, sticky="w")
        self.restock_qty_entry = ctk.CTkEntry(self.action_frame, width=120)
        self.restock_qty_entry.grid(row=12, column=1, padx=5, pady=2, sticky="ew")
        
        self.restock_button = ctk.CTkButton(self.action_frame, text="➕ Record Restock", command=self.handle_restock)
        self.restock_button.grid(row=13, column=0, columnspan=2, pady=(5, 10), sticky="ew")

        # Initialize cart display
        self.update_cart_display()

    def load_inventory_list(self):
        """Fetches data and populates the scrollable list."""
        # 1. Clear old widgets
        for widget in self.scrollable_list.winfo_children():
            widget.destroy()

        data = get_all_products_with_inventory()

        # 2. Draw Header (Row 0)
        header_text = ["ID", "Manufacturer", "Name", "Stock Qty", "Price", "Reorder Pt."]
        for i, text in enumerate(header_text):
            ctk.CTkLabel(self.scrollable_list, text=text, font=ctk.CTkFont(weight="bold"), anchor="center").grid(row=0, column=i, padx=10, pady=5)

        # 3. Draw Data Rows
        for row_index, product in enumerate(data):
            row = row_index + 1
            
            # Highlight stock if below reorder point
            stock_qty = product['quantity_on_hand']
            reorder_pt = product['reorder_point']
            text_color = "red" if stock_qty <= reorder_pt else "white"

            ctk.CTkLabel(self.scrollable_list, text=product['product_id'], anchor="center").grid(row=row, column=0, padx=10, pady=2, sticky="ew")
            ctk.CTkLabel(self.scrollable_list, text=product['manufacturer'], anchor="center").grid(row=row, column=1, padx=10, pady=2, sticky="ew")
            ctk.CTkLabel(self.scrollable_list, text=product['name'], anchor="center").grid(row=row, column=2, padx=10, pady=2, sticky="ew")
            ctk.CTkLabel(self.scrollable_list, text=stock_qty, text_color=text_color, anchor="center").grid(row=row, column=3, padx=10, pady=2, sticky="ew")
            ctk.CTkLabel(self.scrollable_list, text=f"₱{product['unit_price']:.2f}", anchor="center").grid(row=row, column=4, padx=10, pady=2, sticky="ew")
            ctk.CTkLabel(self.scrollable_list, text=reorder_pt, anchor="center").grid(row=row, column=5, padx=10, pady=2, sticky="ew")

    def add_item_to_cart(self):
        """Adds an item to the shopping cart."""
        try:
            product_id = int(self.sale_id_entry.get())
            quantity = int(self.sale_qty_entry.get())
            
            if quantity <= 0:
                print("Error: Quantity must be greater than 0.")
                return
            
            # Get product info
            product_data = get_product_by_id(product_id)
            if not product_data:
                print(f"Error: Product ID {product_id} not found.")
                return
            
            # Check stock availability
            if product_data['quantity_on_hand'] < quantity:
                print(f"Error: Insufficient stock. Available: {product_data['quantity_on_hand']}")
                return
            
            # Add to cart
            self.current_cart_items.append({
                'product_id': product_id,
                'qty': quantity,
                'price': product_data['unit_price'],
                'name': product_data['name']
            })
            
            print(f"Added {quantity}x {product_data['name']} to cart.")
            self.sale_id_entry.delete(0, ctk.END)
            self.sale_qty_entry.delete(0, ctk.END)
            self.update_cart_display()
            
        except ValueError:
            print("Error: Product ID and Quantity must be valid numbers.")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def update_cart_display(self):
        """Refreshes the cart display."""
        # Clear existing widgets
        for widget in self.cart_frame.winfo_children():
            widget.destroy()
        
        total = 0.0
        
        # Header row
        ctk.CTkLabel(self.cart_frame, text="Product", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ctk.CTkLabel(self.cart_frame, text="Qty", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ctk.CTkLabel(self.cart_frame, text="Price", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ctk.CTkLabel(self.cart_frame, text="Remove", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        # Item rows
        for idx, item in enumerate(self.current_cart_items, start=1):
            line_total = item['qty'] * item['price']
            total += line_total
            
            ctk.CTkLabel(self.cart_frame, text=item['name']).grid(row=idx, column=0, padx=5, pady=2, sticky="w")
            ctk.CTkLabel(self.cart_frame, text=str(item['qty'])).grid(row=idx, column=1, padx=5, pady=2, sticky="w")
            ctk.CTkLabel(self.cart_frame, text=f"₱{line_total:.2f}").grid(row=idx, column=2, padx=5, pady=2, sticky="w")
            
            remove_btn = ctk.CTkButton(
                self.cart_frame,
                text="❌",
                width=30,
                command=lambda i=idx-1: self.remove_from_cart(i)
            )
            remove_btn.grid(row=idx, column=3, padx=5, pady=2, sticky="w")
        
        # Update total
        self.total_label.configure(text=f"TOTAL: ₱{total:.2f}")

    def remove_from_cart(self, index):
        """Removes an item from the cart by index."""
        if 0 <= index < len(self.current_cart_items):
            removed = self.current_cart_items.pop(index)
            print(f"Removed {removed['name']} from cart.")
            self.update_cart_display()

    def handle_complete_sale(self):
        """Completes the sale transaction and saves to database."""
        if not self.current_cart_items:
            print("Error: Cart is empty. Add items before completing sale.")
            return
        
        customer_name = self.customer_entry.get().strip() or "Walk-in Customer"
        total_amount = sum(item['qty'] * item['price'] for item in self.current_cart_items)
        
        # Call the atomic database transaction
        sale_id = insert_sale_transaction(customer_name, self.current_cart_items, total_amount)
        
        if sale_id:
            print(f"Sale completed successfully! Sale ID: {sale_id}, Total: ₱{total_amount:.2f}")
            self.current_cart_items.clear()
            self.customer_entry.delete(0, ctk.END)
            self.update_cart_display()
            self.load_inventory_list()
            if self.product_manager:
                self.product_manager.load_products()
            
            # Refresh the Sales tab if it exists
            if self.sales_manager:
                self.sales_manager.load_sales()
        else:
            print("Error: Could not complete sale. Check inventory and try again.")

    def handle_restock(self):
        """Records a restock transaction."""
        try:
            product_id = int(self.restock_id_entry.get())
            quantity = int(self.restock_qty_entry.get())
            
            if quantity > 0:
                success = update_inventory_stock(product_id, quantity, is_restock=True)
                if success:
                    print(f"Recorded restock: {quantity} units of ID {product_id}.")
                    self.load_inventory_list()
                    if self.product_manager:
                        self.product_manager.load_products()
                    self.restock_qty_entry.delete(0, ctk.END)
                    self.restock_id_entry.delete(0, ctk.END)

        except ValueError:
            print("Error: Product ID and Quantity must be valid numbers.")

class SupplierManager(ctk.CTkFrame):
    def __init__(self, master, product_manager: ProductManager = None):
        super().__init__(master)
        self.product_manager = product_manager
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=2)  
        self.grid_columnconfigure(1, weight=2)  
        self.grid_rowconfigure(0, weight=1)
        
        self.setup_left_panel() 
        self.setup_right_panel()

    def setup_left_panel(self):
        """Left panel: Supplier CRUD operations"""
        self.left_frame = ctk.CTkFrame(self)
        self.left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.left_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(2, weight=1)

        # --- Input Frame ---
        self.input_frame = ctk.CTkFrame(self.left_frame)
        self.input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.input_frame.grid_columnconfigure((0, 1), weight=1)

        # Supplier Name
        self.name_label = ctk.CTkLabel(self.input_frame, text="Supplier Name:")
        self.name_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.name_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Ivan Electronics")
        self.name_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        # Contact Person
        self.contact_label = ctk.CTkLabel(self.input_frame, text="Contact Person:")
        self.contact_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.contact_entry = ctk.CTkEntry(self.input_frame, placeholder_text="John Doe")
        self.contact_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        # Phone
        self.phone_label = ctk.CTkLabel(self.input_frame, text="Phone:")
        self.phone_label.grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.phone_entry = ctk.CTkEntry(self.input_frame, placeholder_text="555-1234")
        self.phone_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        # Email
        self.email_label = ctk.CTkLabel(self.input_frame, text="Email:")
        self.email_label.grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.email_entry = ctk.CTkEntry(self.input_frame, placeholder_text="john@example.com")
        self.email_entry.grid(row=3, column=1, padx=10, pady=5, sticky="ew")

        # Action Buttons
        self.add_button = ctk.CTkButton(self.input_frame, text="➕ Add Supplier", command=self.add_supplier_command)
        self.add_button.grid(row=6, column=0, columnspan=2, padx=10, pady=10, sticky="ew")



        # --- Display Frame (The List) ---
        self.display_frame = ctk.CTkFrame(self.left_frame)
        self.display_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        self.display_frame.grid_columnconfigure(0, weight=1)
        self.display_frame.grid_rowconfigure(0, weight=1)

        # Create the Scrollable Frame to hold the supplier rows
        self.list_scroll_frame = ctk.CTkScrollableFrame(self.display_frame, label_text="Suppliers List")
        self.list_scroll_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        
        # Configure columns for the supplier list
        self.list_scroll_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)
        
        # Initial data load
        self.load_suppliers()

    def setup_right_panel(self):
        """Right panel: Product-Supplier cost linking"""
        self.right_frame = ctk.CTkFrame(self)
        self.right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(6, weight=1)

        # --- Link Product-Supplier Section ---
        ctk.CTkLabel(self.right_frame, text="LINK PRODUCT TO SUPPLIER", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, pady=(10, 5), sticky="ew")

        # Product Dropdown
        ctk.CTkLabel(self.right_frame, text="Product:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.product_dropdown = ctk.CTkComboBox(self.right_frame, width=120, values=["Select a Product..."])
        self.product_dropdown.grid(row=1, column=1, padx=5, pady=2, sticky="ew")
        self.product_dropdown.set("Select a Product...")
        self.right_frame.grid_columnconfigure(1, weight=1)

        # Supplier Dropdown
        ctk.CTkLabel(self.right_frame, text="Supplier:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.supplier_dropdown = ctk.CTkComboBox(self.right_frame, width=120, values=["Select a Supplier..."])
        self.supplier_dropdown.grid(row=2, column=1, padx=5, pady=2, sticky="ew")
        self.supplier_dropdown.set("Select a Supplier...")
        self.right_frame.grid_columnconfigure(1, weight=1)

        # Cost Price
        ctk.CTkLabel(self.right_frame, text="Cost Price:").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.cost_price_entry = ctk.CTkEntry(self.right_frame, width=120, placeholder_text="99.99")
        self.cost_price_entry.grid(row=3, column=1, padx=5, pady=2, sticky="ew")

        # Insert Button
        self.link_button = ctk.CTkButton(self.right_frame, text="🔗 Link Product", command=self.link_product_supplier)
        self.link_button.grid(row=4, column=0, columnspan=2, pady=(5, 10), sticky="ew")

        # --- Display Product-Supplier Links (compact label) ---
        ctk.CTkLabel(self.right_frame, text="PRODUCT COSTS", font=ctk.CTkFont(weight="bold", size=12)).grid(row=5, column=0, columnspan=2, sticky="ew")

        # Scrollable frame for costs (expandable)
        self.cost_scroll_frame = ctk.CTkScrollableFrame(self.right_frame)
        self.cost_scroll_frame.grid(row=6, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        self.cost_scroll_frame.grid_columnconfigure(0, weight=2)  
        self.cost_scroll_frame.grid_columnconfigure(1, weight=2)  
        self.cost_scroll_frame.grid_columnconfigure(2, weight=1)  
        self.cost_scroll_frame.grid_columnconfigure(3, weight=2)  

        self.load_dropdowns()
        self.load_product_costs()

    # --- Left Panel Commands ---

    def add_supplier_command(self):
        name = self.name_entry.get().strip()
        contact_person = self.contact_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()

        if not name:
            print("Supplier name is required")
            return

        insert_supplier(Supplier(
            name=name,
            contact_person=contact_person or "Unknown",
            phone=phone or "N/A",
            email=email or "N/A"
        ))
        
        # Clear the form
        self.name_entry.delete(0, ctk.END)
        self.contact_entry.delete(0, ctk.END)
        self.phone_entry.delete(0, ctk.END)
        self.email_entry.delete(0, ctk.END)

        self.load_suppliers()
        self.load_dropdowns()

    def update_supplier_command(self):
        """Updates the selected supplier's information."""
        name = self.name_entry.get().strip()
        contact_person = self.contact_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()

        if not name:
            print("Supplier name is required")
            return

        supplier_id = 1
        
        success = update_supplier(supplier_id, name, contact_person, phone, email)
        
        if success:
            print(f"Supplier ID {supplier_id} updated successfully.")
            self.name_entry.delete(0, ctk.END)
            self.contact_entry.delete(0, ctk.END)
            self.phone_entry.delete(0, ctk.END)
            self.email_entry.delete(0, ctk.END)
            self.load_suppliers()
        else:
            print("Error: Could not update supplier.")

    def open_update_supplier_window(self, supplier):
        """Open a popup to edit a supplier's details."""
        win = ctk.CTkToplevel(self)
        win.title(f"Update Supplier - {supplier['name']}")
        win.geometry("400x320")
        win.grab_set()
        win.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(win, text="Name:").grid(row=0, column=0, padx=10, pady=8, sticky="w")
        name_entry = ctk.CTkEntry(win)
        name_entry.insert(0, supplier["name"])
        name_entry.grid(row=0, column=1, padx=10, pady=8, sticky="ew")

        ctk.CTkLabel(win, text="Contact Person:").grid(row=1, column=0, padx=10, pady=8, sticky="w")
        contact_entry = ctk.CTkEntry(win)
        contact_entry.insert(0, supplier["contact_person"])
        contact_entry.grid(row=1, column=1, padx=10, pady=8, sticky="ew")

        ctk.CTkLabel(win, text="Phone:").grid(row=2, column=0, padx=10, pady=8, sticky="w")
        phone_entry = ctk.CTkEntry(win)
        phone_entry.insert(0, supplier["phone"])
        phone_entry.grid(row=2, column=1, padx=10, pady=8, sticky="ew")

        ctk.CTkLabel(win, text="Email:").grid(row=3, column=0, padx=10, pady=8, sticky="w")
        email_entry = ctk.CTkEntry(win)
        email_entry.insert(0, supplier["email"])
        email_entry.grid(row=3, column=1, padx=10, pady=8, sticky="ew")

        def save():
            name = name_entry.get().strip()
            contact = contact_entry.get().strip()
            phone = phone_entry.get().strip()
            email = email_entry.get().strip()
            if not name:
                print("Supplier name is required")
                return
            ok = update_supplier(supplier["supplier_id"], name, contact or "Unknown", phone or "N/A", email or "N/A")
            if ok:
                print(f"Supplier ID {supplier['supplier_id']} updated.")
                self.load_suppliers()
                self.load_dropdowns()
                self.load_product_costs() 
                win.destroy()
            else:
                print("Error: Could not update supplier.")

        btn_frame = ctk.CTkFrame(win)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15, padx=10, sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(btn_frame, text="💾 Save", command=save).grid(row=0, column=0, padx=6, sticky="ew")
        ctk.CTkButton(btn_frame, text="❌ Cancel", command=win.destroy).grid(row=0, column=1, padx=6, sticky="ew")

    def delete_supplier_command(self, supplier_id):
        """Calls the database DELETE function and refreshes the list."""
        delete_supplier(supplier_id)
        self.load_suppliers()
        self.load_dropdowns()
        self.load_product_costs()

    def load_suppliers(self):
        """Fetches all suppliers and generates dynamic list widgets in the scrollable frame."""
        all_suppliers = get_all_suppliers()

        # --- Clear existing widgets ---
        for widget in self.list_scroll_frame.winfo_children():
            widget.destroy()

        # --- Create Header Row ---
        ctk.CTkLabel(self.list_scroll_frame, text="ID", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Name", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Contact Person", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Phone", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Email", font=ctk.CTkFont(weight="bold")).grid(row=0, column=4, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.list_scroll_frame, text="Actions", font=ctk.CTkFont(weight="bold")).grid(row=0, column=5, padx=10, pady=5, sticky="w")

        # --- Populate List with Data ---
        for index, supplier in enumerate(all_suppliers):
            row = index + 1
            supplier_id = supplier["supplier_id"]

            ctk.CTkLabel(self.list_scroll_frame, text=str(supplier_id)).grid(row=row, column=0, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.list_scroll_frame, text=supplier["name"]).grid(row=row, column=1, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.list_scroll_frame, text=supplier["contact_person"]).grid(row=row, column=2, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.list_scroll_frame, text=supplier["phone"]).grid(row=row, column=3, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.list_scroll_frame, text=supplier["email"]).grid(row=row, column=4, padx=10, pady=5, sticky="w")

            actions = ctk.CTkFrame(self.list_scroll_frame, fg_color="transparent")
            actions.grid(row=row, column=5, padx=10, pady=5, sticky="w")
            actions.grid_columnconfigure((0, 1), weight=1)

            ctk.CTkButton(
                actions, text="✏️ Update", width=80,
                command=lambda s=supplier: self.open_update_supplier_window(s)
            ).grid(row=0, column=0, padx=2)

            ctk.CTkButton(
                actions, text="❌ Delete", width=80,
                command=lambda sid=supplier_id: self.delete_supplier_command(sid)
            ).grid(row=0, column=1, padx=2)

        print(f"Loaded {len(all_suppliers)} suppliers into the list view.")

    # --- Right Panel Commands ---

    def load_dropdowns(self):
        """Load products and suppliers into dropdowns"""
        try:
            products = get_all_products_with_inventory()
            suppliers = get_all_suppliers()

            if not products:
                print("No products found in database")
                product_options = []
            else:
                product_options = [f"{p['product_id']} - {p['name']}" for p in products]

            if not suppliers:
                print("No suppliers found in database")
                supplier_options = []
            else:
                supplier_options = [f"{s['supplier_id']} - {s['name']}" for s in suppliers]

            self.product_dropdown.configure(values=product_options)
            self.supplier_dropdown.configure(values=supplier_options)
            
            print(f"Loaded {len(product_options)} products and {len(supplier_options)} suppliers into dropdowns")
        except Exception as e:
            print(f"Error loading dropdowns: {e}")

    def link_product_supplier(self):
        """Links a product to a supplier with cost price"""
        try:
            product_str = self.product_dropdown.get().strip()
            supplier_str = self.supplier_dropdown.get().strip()
            cost_price_str = self.cost_price_entry.get().strip()

            if not product_str or not supplier_str or not cost_price_str:
                print(f"Debug - Product: '{product_str}', Supplier: '{supplier_str}', Cost: '{cost_price_str}'")
                print("Please select both product and supplier, and enter cost price")
                return

            cost_price = float(cost_price_str)
            
            # Extract IDs from dropdown values
            product_id = int(product_str.split(" - ")[0])
            supplier_id = int(supplier_str.split(" - ")[0])

            success = insert_product_supplier(product_id, supplier_id, cost_price)
            if success:
                print(f"Product {product_id} linked to Supplier {supplier_id} with cost ₱{cost_price:.2f}")
                self.cost_price_entry.delete(0, ctk.END)
                self.product_dropdown.set("")
                self.supplier_dropdown.set("")
                self.load_product_costs()
                self.load_dropdowns()
            else:
                print("Error: Could not link product and supplier (may already exist)")

        except ValueError as e:
            print(f"Error: Cost price must be a valid number. Details: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def delete_product_supplier_link(self, product_id, supplier_id):
        """Deletes the product-supplier link"""
        delete_product_supplier_link(product_id, supplier_id)
        self.load_product_costs()

    def load_product_costs(self):
        """Fetches all product-supplier links and displays them"""
        all_costs = get_all_product_costs()

        # --- Clear existing widgets ---
        for widget in self.cost_scroll_frame.winfo_children():
            widget.destroy()

        # --- Create Header Row ---
        ctk.CTkLabel(self.cost_scroll_frame, text="Product", font=ctk.CTkFont(weight="bold"), anchor="center").grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(self.cost_scroll_frame, text="Supplier", font=ctk.CTkFont(weight="bold"), anchor="center").grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(self.cost_scroll_frame, text="Cost Price", font=ctk.CTkFont(weight="bold"), anchor="center").grid(row=0, column=2, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(self.cost_scroll_frame, text="Actions", font=ctk.CTkFont(weight="bold"), anchor="center").grid(row=0, column=3, padx=10, pady=5, sticky="ew")

        # --- Populate List with Data ---
        for index, cost in enumerate(all_costs):
            row = index + 1

            ctk.CTkLabel(self.cost_scroll_frame, text=cost['product_name']).grid(row=row, column=0, padx=10, pady=5, sticky="ew")
            ctk.CTkLabel(self.cost_scroll_frame, text=cost['supplier_name']).grid(row=row, column=1, padx=10, pady=5, sticky="ew")
            ctk.CTkLabel(self.cost_scroll_frame, text=f"₱{cost['supplier_price']:.2f}").grid(row=row, column=2, padx=10, pady=5, sticky="ew")

            # Actions frame for Update and Delete buttons
            product_id = cost['product_id']
            supplier_id = cost['supplier_id']
            
            actions = ctk.CTkFrame(self.cost_scroll_frame, fg_color="transparent")
            actions.grid(row=row, column=3, padx=10, pady=5, sticky="w")
            actions.grid_columnconfigure((0, 1), weight=1)

            update_btn = ctk.CTkButton(
                actions,
                text="💰 Update Price",
                width=60,
                command=lambda pid=product_id, sid=supplier_id, cp=cost['supplier_price']: self.open_update_cost_window(pid, sid, cp)
            )
            update_btn.grid(row=0, column=0, padx=2)

            delete_btn = ctk.CTkButton(
                actions,
                text="❌ Delete",
                width=80,
                command=lambda pid=product_id, sid=supplier_id: self.delete_product_supplier_link(pid, sid)
            )
            delete_btn.grid(row=0, column=1, padx=2)

        print(f"Loaded {len(all_costs)} product-supplier links.")
        
    def open_update_cost_window(self, product_id, supplier_id, current_price):
        """Open a popup to update the cost price for a product-supplier link."""
        win = ctk.CTkToplevel(self)
        win.title(f"Update Cost Price")
        win.geometry("350x150")
        win.grab_set()
        win.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(win, text="New Cost Price:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        price_entry = ctk.CTkEntry(win)
        price_entry.insert(0, str(current_price))
        price_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        def save():
            try:
                new_price = float(price_entry.get())
                ok = update_supplier_cost(product_id, supplier_id, new_price)
                if ok:
                    print(f"Cost price updated for Product {product_id}, Supplier {supplier_id}")
                    self.load_product_costs()
                    win.destroy()
                else:
                    print("Error: Could not update cost price.")
            except ValueError:
                print("Error: Cost price must be a valid number.")

        btn_frame = ctk.CTkFrame(win)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=15, padx=10, sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(btn_frame, text="💾 Save", command=save).grid(row=0, column=0, padx=6, sticky="ew")
        ctk.CTkButton(btn_frame, text="❌ Cancel", command=win.destroy).grid(row=0, column=1, padx=6, sticky="ew")

class SalesManager(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # --- Title ---
        title_frame = ctk.CTkFrame(self)
        title_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        ctk.CTkLabel(title_frame, text="Sales History", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=10)
        

        
        # --- Sales List Frame ---
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.list_frame.grid_columnconfigure(0, weight=1)
        self.list_frame.grid_rowconfigure(0, weight=1)

        # Create the Scrollable Frame to hold the sales rows
        self.sales_scroll_frame = ctk.CTkScrollableFrame(self.list_frame, label_text="All Sales Transactions")
        self.sales_scroll_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        
        # Configure columns for the sales list
        self.sales_scroll_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        # Initial data load
        self.load_sales()

    def load_sales(self):
        """Fetches all sales and displays them in a list."""
        all_sales = get_recent_sales(limit=100)  # Get last 100 sales

        # --- Clear existing widgets ---
        for widget in self.sales_scroll_frame.winfo_children():
            widget.destroy()

        # --- Create Header Row ---
        ctk.CTkLabel(self.sales_scroll_frame, text="Sale ID", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.sales_scroll_frame, text="Date & Time", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.sales_scroll_frame, text="Customer", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.sales_scroll_frame, text="Total Amount", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(self.sales_scroll_frame, text="Actions", font=ctk.CTkFont(weight="bold")).grid(row=0, column=4, padx=10, pady=5, sticky="w")

        # --- Populate List with Data ---
        for index, sale in enumerate(all_sales):
            row = index + 1
            sale_id = sale['sale_id']
            
            # Sale ID
            ctk.CTkLabel(self.sales_scroll_frame, text=str(sale_id)).grid(row=row, column=0, padx=10, pady=5, sticky="w")

            # Date & Time
            ctk.CTkLabel(self.sales_scroll_frame, text=sale['sale_date']).grid(row=row, column=1, padx=10, pady=5, sticky="w")

            # Customer Name
            ctk.CTkLabel(self.sales_scroll_frame, text=sale['customer_name']).grid(row=row, column=2, padx=10, pady=5, sticky="w")

            # Total Amount
            ctk.CTkLabel(self.sales_scroll_frame, text=f"₱{sale['total_amount']:.2f}").grid(row=row, column=3, padx=10, pady=5, sticky="w")

            # Actions Frame
            actions_frame = ctk.CTkFrame(self.sales_scroll_frame, fg_color="transparent")
            actions_frame.grid(row=row, column=4, padx=10, pady=5, sticky="w")
            
            # View Details Button
            details_btn = ctk.CTkButton(
                actions_frame, 
                text="📋 View Details", 
                width=100, 
                command=lambda sid=sale_id: self.open_sale_details(sid)
            )
            details_btn.grid(row=0, column=0, padx=2)

        print(f"Loaded {len(all_sales)} sales transactions.")

    def open_sale_details(self, sale_id):
        """Opens a popup window showing details of a specific sale."""
        sale_items = get_sale_line_items(sale_id)
        
        # Get sale header info
        all_sales = get_recent_sales(limit=100)
        sale_header = None
        for sale in all_sales:
            if sale['sale_id'] == sale_id:
                sale_header = sale
                break
        
        if not sale_header:
            print(f"Sale ID {sale_id} not found.")
            return
        
        # Create popup window
        details_window = ctk.CTkToplevel(self)
        details_window.title(f"Sale Details - Order #{sale_id}")
        details_window.geometry("600x400")
        details_window.grab_set()
        
        # Configure grid
        details_window.grid_columnconfigure(0, weight=1)
        details_window.grid_rowconfigure(2, weight=1)
        
        # --- Header Info ---
        header_frame = ctk.CTkFrame(details_window)
        header_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        header_frame.grid_columnconfigure((1, 3), weight=1)
        
        ctk.CTkLabel(header_frame, text="Sale ID:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ctk.CTkLabel(header_frame, text=str(sale_header['sale_id'])).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ctk.CTkLabel(header_frame, text="Customer:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ctk.CTkLabel(header_frame, text=sale_header['customer_name']).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        ctk.CTkLabel(header_frame, text="Date:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        ctk.CTkLabel(header_frame, text=sale_header['sale_date']).grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        # --- Items List ---
        ctk.CTkLabel(details_window, text="Items Purchased:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=0, padx=10, pady=(10, 5), sticky="w")
        
        items_frame = ctk.CTkScrollableFrame(details_window)
        items_frame.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        items_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Header for items
        ctk.CTkLabel(items_frame, text="Manufacturer", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(items_frame, text="Product Name", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(items_frame, text="Qty", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(items_frame, text="Unit Price", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(items_frame, text="Line Total", font=ctk.CTkFont(weight="bold")).grid(row=0, column=4, padx=10, pady=5, sticky="w")

        
        # Item rows
        total = 0.0
        for idx, item in enumerate(sale_items, start=1):
            line_total = item['quantity_sold'] * item['selling_price']
            total += line_total
            
            ctk.CTkLabel(items_frame, text=item['manufacturer']).grid(row=idx, column=0, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(items_frame, text=item['product_name']).grid(row=idx, column=1, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(items_frame, text=str(item['quantity_sold'])).grid(row=idx, column=2, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(items_frame, text=f"₱{item['selling_price']:.2f}").grid(row=idx, column=3, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(items_frame, text=f"₱{line_total:.2f}").grid(row=idx, column=4, padx=10, pady=5, sticky="w")
                
        # --- Total ---
        total_frame = ctk.CTkFrame(details_window)
        total_frame.grid(row=3, column=0, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(total_frame, text=f"₱{sale_header['total_amount']:.2f}", font=ctk.CTkFont(size=14, weight="bold")).pack(side="right", padx=5)
        ctk.CTkLabel(total_frame, text="TOTAL:", font=ctk.CTkFont(size=14, weight="bold")).pack(side="right", padx=10)
        # --- Close Button ---
        close_btn = ctk.CTkButton(details_window, text="❌ Close", command=details_window.destroy)
        close_btn.grid(row=4, column=0, padx=10, pady=10, sticky="ew")

if __name__ == "__main__":    
    app = App()
    app.mainloop()