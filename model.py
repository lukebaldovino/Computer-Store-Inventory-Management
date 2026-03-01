from dataclasses import dataclass

@dataclass
class Product:
    """Represents a unique computer component product."""
    product_id: int = None
    name: str = ""
    category: str = ""
    manufacturer: str = ""
    model_number: str = ""
    unit_price: float = 0.0

@dataclass
class Inventory:
    """Represents the stock level of a product."""
    inventory_id: int = None
    product_id: int = None  # Foreign Key
    quantity_on_hand: int = 0
    reorder_point: int = 5
    last_restock_date: str = "N/A"

@dataclass
class Supplier:
    """Represents a vendor/supplier."""
    supplier_id: int = None
    name: str = ""
    contact_person: str = ""
    phone: str = ""
    email: str = ""

@dataclass
class Sale:
    """Represents a single sales transaction (the order header)."""
    sale_id: int = None
    sale_date: str = "" # Stored as a formatted string (YYYY-MM-DD HH:MM:SS)
    total_amount: float = 0.0
    customer_name: str = ""

@dataclass
class SaleItem:
    """Represents a single line item within a sale transaction."""
    detail_id: int = None
    sale_id: int = None      # Foreign Key to the Sale header
    product_id: int = None   # Foreign Key to the Product sold
    quantity_sold: int = 0
    selling_price: float = 0.0