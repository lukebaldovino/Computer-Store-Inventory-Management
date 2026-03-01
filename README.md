# Decagon Computers Inventory Management System

A comprehensive desktop application for managing computer component inventory, suppliers, and sales transactions for Decagon Computers.

## Overview

This system provides a complete inventory management solution with a modern GUI built using Python, SQLite and CustomTkinter. It features product management, inventory tracking, supplier relationships, and sales transaction recording.

## Features

### 📦 Product Management
- **Add Products**: Create new computer components with name, category, manufacturer, model number, and unit price
- **View Products**: Display all products in a sortable list with inventory quantities
- **Update Products**: Edit product details (name, category, manufacturer, model, price)
- **Delete Products**: Remove products from the system (automatically cascades to inventory and sales records)


### 📊 Inventory Status
- **Real-Time Stock Levels**: View current quantity on hand for each product
- **Reorder Point Alerts**: Products below reorder point are highlighted in red
- **Shopping Cart**: Add items to cart for batch sales processing
- **Complete Sales**: Process transactions with automatic inventory decrement
- **Restock Management**: Record incoming stock and update inventory levels

### 🏪 Supplier Management
- **Add Suppliers**: Register new suppliers with contact information
- **Supplier Directory**: Maintain complete supplier database with phone and email
- **Update Supplier Info**: Edit supplier details
- **Link Products to Suppliers**: Establish relationships between products and suppliers with cost pricing
- **Track Supplier Costs**: View and update pricing for each product-supplier combination

### 💳 Sales Management
- **Sales History**: View all completed sales transactions
- **Transaction Details**: See itemized breakdown of each sale including quantity, price, and totals
- **Customer Tracking**: Record customer name with each sale
- **Automatic Inventory Updates**: Stock levels automatically adjust when sales are completed

## Project Structure

```
DBMS_final_project/
├── main.py                          # Main GUI application
├── database.py                      # Database operations and queries
├── model.py                         # Data models (Product, Supplier, Sale, etc.)
├── inventory_management.db          # SQLite database (auto-created)
├── README.md                        # This file
```

## Installation

### Requirements
- Python 3.8+
- SQLite3 (included with Python)

### Dependencies
```bash
pip install customtkinter
```

### Setup
1. Clone or download the project
2. Install dependencies:
   ```bash
   pip install customtkinter
   ```
3. Run the application:
   ```bash
   python main.py
   ```

The database (`inventory_management.db`) will be automatically created on first run.

## Database Schema

### Products Table
- `product_id`: Unique identifier (Primary Key)
- `name`: Product name
- `category`: Category (e.g., GPU, CPU, Storage)
- `manufacturer`: Brand/manufacturer name
- `model_number`: Product model identifier
- `unit_price`: Selling price per unit

### Inventory Table
- `inventory_id`: Unique identifier
- `product_id`: Reference to Products table
- `quantity_on_hand`: Current stock quantity
- `reorder_point`: Threshold for low stock alert (default: 5)
- `last_restock_date`: Date of last restock

### Suppliers Table
- `supplier_id`: Unique identifier
- `name`: Supplier company name
- `contact_person`: Primary contact name
- `phone`: Contact phone number
- `email`: Contact email address

### Product_Suppliers Table
- `product_id`: Reference to Products table
- `supplier_id`: Reference to Suppliers table
- `supplier_price`: Cost price from this supplier

### Sales Table
- `sale_id`: Unique transaction identifier
- `sale_date`: Date and time of sale
- `total_amount`: Total transaction amount
- `customer_name`: Customer name (or "Walk-in Customer")

### Sale_Items Table
- `detail_id`: Unique line item identifier
- `sale_id`: Reference to Sales table
- `product_id`: Reference to Products table
- `quantity_sold`: Units sold in this line item
- `selling_price`: Unit price at time of sale

## Usage Guide

### Adding a Product
1. Navigate to the **Products** tab
2. Fill in product details (Name, Category, Manufacturer, Model, Price, Quantity)
3. Click **➕ Add Product**
4. Product appears in the list below

### Recording a Sale
1. Navigate to the **Inventory Status** tab
2. Enter Product ID and Quantity in the "SELL ITEM" section
3. Click **🛒 Add to Cart**
4. Repeat for additional items
5. Enter customer name (optional)
6. Click **✅ Complete Sale**
7. Inventory automatically updates

### Restocking Items
1. Navigate to the **Inventory Status** tab
2. In the "RESTOCK ITEM" section, enter Product ID and Quantity
3. Click **➕ Record Restock**

### Managing Suppliers
1. Navigate to the **Suppliers** tab
2. **Left Panel**: Add/Edit/Delete suppliers
3. **Right Panel**: Link products to suppliers and set cost prices
4. Use the dropdowns to select products and suppliers
5. Enter supplier cost price and click **🔗 Link Product**

### Viewing Sales Details
1. Navigate to the **Sales** tab
2. All transactions appear in chronological order
3. Click **📋 View Details** on any sale to see:
   - Sale ID and date
   - Customer name
   - Itemized list (manufacturer, product, quantity, price, line total)
   - Transaction total

## Key Features 
### Reorder Point System
- Default reorder point is set to 5 units per product
- Products with stock at or below reorder point are highlighted in red in the Inventory tab
- Helps identify items that need restocking

### Atomic Transactions
- Sales transactions are atomic: either all items sell and inventory decrements, or the entire transaction rolls back
- Prevents inventory inconsistencies

### Cascading Deletes
- Deleting a product automatically removes associated inventory, product-supplier links, and sales records
- Maintains database integrity

### Dynamic Dropdown Updates
- When products are added/deleted, supplier linking dropdowns update automatically
- Ensures accurate product-supplier relationships

## GUI Components
- **CustomTkinter**: For modern theme
- **Tabbed Interface**: Four main tabs for different operations
- **Scrollable Lists**: Handle large datasets with scrollable frames
- **Modal Dialogs**: Update windows for editing records
- **Real-Time Updates**: Changes in one tab reflect across the application

## Currency

All prices are displayed in Philippine Pesos (₱)

## Notes

- The database persists between sessions in `inventory_management.db`
- All timestamps are in format: YYYY-MM-DD HH:MM:SS
- Customer names are optional for sales (defaults to "Walk-in Customer")
- All deletions cascade properly to maintain referential integrity



## License
This project is for school and academic requirement purposes only


