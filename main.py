from mcp.server.fastmcp import FastMCP
from db.database import Session, engine, Base
from db.models import Customer,Product,Orders,OrderItem,Payment,OrderStatus,PaymentStatus,PaymentMethod
from decimal import Decimal
from datetime import datetime

mcp = FastMCP("Crochet-Agent")

# Ensure tables exist
Base.metadata.create_all(bind=engine)


# ==================== CUSTOMER MANAGEMENT ==================== #

@mcp.tool()
async def add_customer(name: str, phone: str = None, email: str = None, address: str = None) -> str:
    """
    Add a new customer to the database.
    
    Args:
        name: Full name of the customer
        phone: Contact number (optional)
        email: Email address (optional)
        address: Customer address (optional)
    """
    session = Session()
    try:
        # Check if customer already exists by name and phone/email
        existing = session.query(Customer).filter(Customer.name == name).first()
        if existing:
            return f"⚠️ Customer '{name}' already exists (ID: {existing.customer_id})."

        customer = Customer(name=name, phone=phone, email=email, address=address)
        session.add(customer)
        session.commit()
        session.refresh(customer)

        return (
            f"✅ Customer added successfully!\n"
            f"ID: {customer.customer_id}\n"
            f"Name: {customer.name}\n"
            f"Phone: {customer.phone or 'N/A'}\n"
            f"Email: {customer.email or 'N/A'}\n"
            f"Address: {customer.address or 'N/A'}"
        )

    except Exception as e:
        session.rollback()
        return f"❌ Error adding customer: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def get_customer(customer_id: int) -> str:
    """
    Retrieve details of a specific customer.
    
    Args:
        customer_id: Customer's unique ID
    """
    session = Session()
    try:
        customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            return f"❌ Customer ID {customer_id} not found."

        return (
            f"📋 Customer Details:\n"
            f"ID: {customer.customer_id}\n"
            f"Name: {customer.name}\n"
            f"Phone: {customer.phone or 'N/A'}\n"
            f"Email: {customer.email or 'N/A'}\n"
            f"Address: {customer.address or 'N/A'}\n"
            f"Total Orders: {len(customer.orders)}"
        )
    except Exception as e:
        return f"❌ Error fetching customer: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def list_customers() -> str:
    """
    List all customers in the database.
    """
    session = Session()
    try:
        customers = session.query(Customer).all()
        if not customers:
            return "📋 No customers found."

        result = f"📋 Total Customers: {len(customers)}\n\n"
        for c in customers:
            result += f"ID: {c.customer_id} | Name: {c.name} | Phone: {c.phone or 'N/A'} | Email: {c.email or 'N/A'}\n"
        return result
    except Exception as e:
        return f"❌ Error listing customers: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def update_customer(customer_id: int, name: str = None, phone: str = None, email: str = None, address: str = None) -> str:
    """
    Update customer information.
    
    Args:
        customer_id: Customer's unique ID
        name: New name (optional)
        phone: New phone number (optional)
        email: New email (optional)
        address: New address (optional)
    """
    session = Session()
    try:
        customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            return f"❌ Customer ID {customer_id} not found."

        if name: customer.name = name
        if phone: customer.phone = phone
        if email: customer.email = email
        if address: customer.address = address

        session.commit()
        return f"✅ Customer '{customer.name}' (ID: {customer_id}) updated successfully!"
    except Exception as e:
        session.rollback()
        return f"❌ Error updating customer: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def delete_customer(customer_id: int) -> str:
    """
    Delete a customer from the database (and their related orders if cascade is enabled).
    
    Args:
        customer_id: Customer's unique ID
    """
    session = Session()
    try:
        customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            return f"❌ Customer ID {customer_id} not found."

        name = customer.name
        session.delete(customer)
        session.commit()

        return f"✅ Customer '{name}' (ID: {customer_id}) deleted successfully."
    except Exception as e:
        session.rollback()
        return f"❌ Error deleting customer: {str(e)}"
    finally:
        session.close()

# ==================== PRODUCT MANAGEMENT ==================== #

@mcp.tool()
async def add_product(name: str, price: float, color: str = None, description: str = None) -> str:
    """
    Add a new product to the database.

    Args:
        name: Product name
        price: Product price (in INR)
        color: Optional product color
        description: Optional product description
    """
    session = Session()
    try:
        existing = session.query(Product).filter(Product.name == name).first()
        if existing:
            return f"⚠️ Product '{name}' already exists (ID: {existing.product_id})."

        product = Product(
            name=name,
            price=Decimal(str(price)),
            color=color,
            description=description
        )
        session.add(product)
        session.commit()
        session.refresh(product)

        return (
            f"✅ Product added successfully!\n"
            f"ID: {product.product_id}\n"
            f"Name: {product.name}\n"
            f"Price: ₹{product.price}\n"
            f"Color: {product.color or 'N/A'}\n"
            f"Description: {product.description or 'N/A'}"
        )
    except Exception as e:
        session.rollback()
        return f"❌ Error adding product: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def get_product(product_id: int) -> str:
    """
    Retrieve details of a specific product.

    Args:
        product_id: Product's unique ID
    """
    session = Session()
    try:
        product = session.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return f"❌ Product ID {product_id} not found."

        return (
            f"📦 Product Details:\n"
            f"ID: {product.product_id}\n"
            f"Name: {product.name}\n"
            f"Price: ₹{product.price}\n"
            f"Color: {product.color or 'N/A'}\n"
            f"Description: {product.description or 'N/A'}"
        )
    except Exception as e:
        return f"❌ Error fetching product: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def list_products() -> str:
    """
    List all products in the database.
    """
    session = Session()
    try:
        products = session.query(Product).all()
        if not products:
            return "📦 No products found."

        result = f"📦 Total Products: {len(products)}\n\n"
        for p in products:
            result += (
                f"ID: {p.product_id} | Name: {p.name} | "
                f"Price: ₹{p.price} | Color: {p.color or 'N/A'}\n"
            )
        return result
    except Exception as e:
        return f"❌ Error listing products: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def update_product(product_id: int, name: str = None, price: float = None, color: str = None, description: str = None) -> str:
    """
    Update product information.

    Args:
        product_id: Product's unique ID
        name: New name (optional)
        price: New price (optional)
        color: New color (optional)
        description: New description (optional)
    """
    session = Session()
    try:
        product = session.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return f"❌ Product ID {product_id} not found."

        if name:
            product.name = name
        if price is not None:
            product.price = Decimal(str(price))
        if color:
            product.color = color
        if description:
            product.description = description

        session.commit()
        return f"✅ Product '{product.name}' (ID: {product_id}) updated successfully!"
    except Exception as e:
        session.rollback()
        return f"❌ Error updating product: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def delete_product(product_id: int) -> str:
    """
    Delete a product from the database.

    Args:
        product_id: Product's unique ID
    """
    session = Session()
    try:
        product = session.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return f"❌ Product ID {product_id} not found."

        name = product.name
        session.delete(product)
        session.commit()

        return f"✅ Product '{name}' (ID: {product_id}) deleted successfully."
    except Exception as e:
        session.rollback()
        return f"❌ Error deleting product: {str(e)}"
    finally:
        session.close()

#--------------------- Order -------------------- #
@mcp.tool()
def add_order(customer_id: int, total_amount: float = 0.0, status: str = "pending", notes: str = None) -> str:
    """Create a new order for a customer."""
    session = Session()
    try:
        order = Orders(
            customer_id=customer_id,
            total_amount=Decimal(str(total_amount)),
            status=OrderStatus(status),
            order_date=datetime.utcnow(),
            notes=notes
        )
        session.add(order)
        session.commit()
        return f"✅ Order created successfully with ID: {order.order_id}"
    except Exception as e:
        session.rollback()
        return f"❌ Error creating order: {e}"
    finally:
        session.close()


@mcp.tool()
def list_orders() -> str:
    """List all orders."""
    session = Session()
    try:
        orders = session.query(Orders).all()
        if not orders:
            return "No orders found."
        return "\n".join([
            f"Order ID: {o.order_id}, Customer ID: {o.customer_id}, Status: {o.status.value}, Total: ₹{o.total_amount}"
            for o in orders
        ])
    finally:
        session.close()


@mcp.tool()
def update_order(order_id: int, status: str = None, total_amount: float = None, notes: str = None) -> str:
    """Update an order."""
    session = Session()
    try:
        order = session.query(Orders).filter(Orders.order_id == order_id).first()
        if not order:
            return f"❌ Order {order_id} not found."
        if status:
            order.status = OrderStatus(status)
        if total_amount is not None:
            order.total_amount = Decimal(str(total_amount))
        if notes:
            order.notes = notes
        session.commit()
        return f"✅ Order {order_id} updated successfully!"
    except Exception as e:
        session.rollback()
        return f"❌ Error updating order: {e}"
    finally:
        session.close()


@mcp.tool()
def delete_order(order_id: int) -> str:
    """Delete an order."""
    session = Session()
    try:
        order = session.query(Orders).filter(Orders.order_id == order_id).first()
        if not order:
            return f"❌ Order {order_id} not found."
        session.delete(order)
        session.commit()
        return f"🗑️ Order {order_id} deleted successfully!"
    except Exception as e:
        session.rollback()
        return f"❌ Error deleting order: {e}"
    finally:
        session.close()
    
#--------------------- OrderItem -------------------- #

@mcp.tool()
def add_order_item(order_id: int, product_id: int, quantity: int, agreed_price: float, color: str = None, size: str = None, notes: str = None) -> str:
    """Add a product to an order."""
    session = Session()
    try:
        item = OrderItem(
            order_id=order_id,
            product_id=product_id,
            quantity=quantity,
            agreed_price=Decimal(str(agreed_price)),
            color=color,
            size=size,
            notes=notes
        )
        session.add(item)
        session.commit()
        return f"✅ Added product {product_id} to order {order_id}."
    except Exception as e:
        session.rollback()
        return f"❌ Error adding order item: {e}"
    finally:
        session.close()


@mcp.tool()
def list_order_items(order_id: int = None) -> str:
    """List all order items, or only for a specific order."""
    session = Session()
    try:
        query = session.query(OrderItem)
        if order_id:
            query = query.filter(OrderItem.order_id == order_id)
        items = query.all()
        if not items:
            return "No order items found."
        return "\n".join([
            f"OrderItem ID: {i.order_item_id}, Order ID: {i.order_id}, Product ID: {i.product_id}, Qty: {i.quantity}, Price: ₹{i.agreed_price}"
            for i in items
        ])
    finally:
        session.close()


@mcp.tool()
def delete_order_item(order_item_id: int) -> str:
    """Delete an order item."""
    session = Session()
    try:
        item = session.query(OrderItem).filter(OrderItem.order_item_id == order_item_id).first()
        if not item:
            return f"❌ OrderItem {order_item_id} not found."
        session.delete(item)
        session.commit()
        return f"🗑️ OrderItem {order_item_id} deleted successfully!"
    except Exception as e:
        session.rollback()
        return f"❌ Error deleting order item: {e}"
    finally:
        session.close()
#--------------------- Payment -------------------- #

@mcp.tool()
def add_payment(order_id: int, amount: float, method: str, status: str = "pending", notes: str = None) -> str:
    """Add a payment for an order."""
    session = Session()
    try:
        payment = Payment(
            order_id=order_id,
            amount=Decimal(str(amount)),
            method=PaymentMethod(method),
            status=PaymentStatus(status),
            payment_date=datetime.utcnow(),
            notes=notes
        )
        session.add(payment)
        session.commit()
        return f"✅ Payment added for Order {order_id}"
    except Exception as e:
        session.rollback()
        return f"❌ Error adding payment: {e}"
    finally:
        session.close()


@mcp.tool()
def list_payments(order_id: int = None) -> str:
    """List all payments or payments for a specific order."""
    session = Session()
    try:
        query = session.query(Payment)
        if order_id:
            query = query.filter(Payment.order_id == order_id)
        payments = query.all()
        if not payments:
            return "No payments found."
        return "\n".join([
            f"Payment ID: {p.payment_id}, Order: {p.order_id}, Amount: ₹{p.amount}, Method: {p.method.value}, Status: {p.status.value}"
            for p in payments
        ])
    finally:
        session.close()


@mcp.tool()
def update_payment_status(payment_id: int, status: str) -> str:
    """Update payment status."""
    session = Session()
    try:
        payment = session.query(Payment).filter(Payment.payment_id == payment_id).first()
        if not payment:
            return f"❌ Payment {payment_id} not found."
        payment.status = PaymentStatus(status)
        session.commit()
        return f"✅ Payment {payment_id} status updated to {status}"
    except Exception as e:
        session.rollback()
        return f"❌ Error updating payment: {e}"
    finally:
        session.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")