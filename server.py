from mcp.server.fastmcp import FastMCP
from db.database import SessionLocal, Base, engine
from db.models import Customer
from sqlalchemy import func

mcp = FastMCP("Crochet-Agent")

# Ensure all tables exist in the database
Base.metadata.create_all(bind=engine)


# ==================== CUSTOMER CRUD ==================== #

@mcp.tool()
async def create_customer(name: str, phone: str = None, email: str = None, address: str = None) -> str:
    """Create a new customer"""
    session = SessionLocal()
    try:
        customer = Customer(name=name, phone=phone, email=email, address=address)
        session.add(customer)
        session.commit()
        session.refresh(customer)

        return f"✅ Customer created successfully: {name} (ID: {customer.customer_id})"
    except Exception as e:
        session.rollback()
        return f"❌ Error creating customer: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def read_customer(customer_id: int) -> str:
    """Fetch customer details by ID"""
    session = SessionLocal()
    try:
        customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            return f"❌ Customer ID {customer_id} not found"

        result = (
            f"📋 Customer Details:\n"
            f"ID: {customer.customer_id}\n"
            f"Name: {customer.name}\n"
            f"Phone: {customer.phone or 'N/A'}\n"
            f"Email: {customer.email or 'N/A'}\n"
            f"Address: {customer.address or 'N/A'}\n"
            f"Total Orders: {len(customer.orders)}"
        )
        return result
    except Exception as e:
        return f"❌ Error reading customer: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def list_customers() -> str:
    """List all customers"""
    session = SessionLocal()
    try:
        customers = session.query(Customer).all()
        if not customers:
            return "📋 No customers found"

        result = f"📋 Total Customers: {len(customers)}\n\n"
        for c in customers:
            result += f"ID: {c.customer_id} | {c.name} | Phone: {c.phone or 'N/A'}\n"
        return result
    except Exception as e:
        return f"❌ Error listing customers: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def update_customer(customer_id: int, name: str = None, phone: str = None, 
                         email: str = None, address: str = None) -> str:
    """Update customer info"""
    session = SessionLocal()
    try:
        customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            return f"❌ Customer ID {customer_id} not found"

        if name: customer.name = name
        if phone: customer.phone = phone
        if email: customer.email = email
        if address: customer.address = address

        session.commit()
        return f"✅ Customer ID {customer_id} updated successfully"
    except Exception as e:
        session.rollback()
        return f"❌ Error updating customer: {str(e)}"
    finally:
        session.close()


@mcp.tool()
async def delete_customer(customer_id: int) -> str:
    """Delete a customer and their orders"""
    session = SessionLocal()
    try:
        customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            return f"❌ Customer ID {customer_id} not found"

        name = customer.name
        session.delete(customer)
        session.commit()
        return f"✅ Customer '{name}' (ID: {customer_id}) deleted successfully"
    except Exception as e:
        session.rollback()
        return f"❌ Error deleting customer: {str(e)}"
    finally:
        session.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")