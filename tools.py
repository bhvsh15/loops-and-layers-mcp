@mcp.tool()
def update_order_status(order_id: int, status: str) -> str:
    """Update the status of an order
    
    Args:
        order_id: ID of the order to update
        status: New status (pending, in_progress, completed, cancelled)
    """
    session = Session()
    try:
        # Validate status
        valid_statuses = ['pending', 'in_progress', 'completed']
        if status not in valid_statuses:
            return f"❌ Invalid status. Must be one of: {', '.join(valid_statuses)}"
        
        order = session.query(Order).filter(Order.id == order_id).first()
        if not order:
            return f"❌ Order with ID {order_id} not found"
        
        old_status = order.status.value
        order.status = OrderStatus[status]
        session.commit()
        
        return f"✅ Order #{order_id} status updated from '{old_status}' to '{status}'"
        
    except Exception as e:
        session.rollback()
        return f"❌ Error updating order: {str(e)}"
    finally:
        session.close()


@mcp.tool()
def get_orders(status: Optional[str] = None, customer: Optional[str] = None) -> List[Dict]:
    """Get orders with optional filtering
    
    Args:
        status: Filter by status (optional)
        customer: Filter by customer name (optional)
    """
    session = Session()
    try:
        query = session.query(Order)
        
        if status:
            if status not in ['pending', 'in_progress', 'completed', 'cancelled']:
                return [{"error": f"Invalid status: {status}"}]
            query = query.filter(Order.status == OrderStatus[status])
        
        if customer:
            query = query.filter(Order.customer_name.ilike(f"%{customer}%"))
        
        orders = query.order_by(Order.created_at.desc()).all()
        
        return [{
            "id": order.id,
            "customer_name": order.customer_name,
            "item": order.item,
            "color": order.color,
            "quantity": order.quantity,
            "unit_price": order.price,
            "total_price": order.quantity * order.price,
            "status": order.status.value,
            "created_at": order.created_at.isoformat() if order.created_at else None
        } for order in orders]
        
    except Exception as e:
        return [{"error": f"Error fetching orders: {str(e)}"}]
    finally:
        session.close()


@mcp.tool()
def delete_order(order_id: int) -> str:
    """Delete an order from the database
    
    Args:
        order_id: ID of the order to delete
    """
    session = Session()
    try:
        order = session.query(Order).filter(Order.id == order_id).first()
        if not order:
            return f"❌ Order with ID {order_id} not found"
        
        order_info = f"{order.quantity}x {order.color} {order.item} for {order.customer_name}"
        session.delete(order)
        session.commit()
        
        return f"✅ Deleted order #{order_id}: {order_info}"
        
    except Exception as e:
        session.rollback()
        return f"❌ Error deleting order: {str(e)}"
    finally:
        session.close()


# Business Analytics Tools
@mcp.tool()
def get_sales_summary(days: int = 30) -> Dict:
    """Get sales summary for the specified number of days
    
    Args:
        days: Number of days to look back (default: 30)
    """
    session = Session()
    try:
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Total sales
        total_revenue = session.query(func.sum(Order.quantity * Order.price)).filter(
            and_(Order.created_at >= cutoff_date, Order.status != OrderStatus.cancelled)
        ).scalar() or 0
        
        # Order counts by status
        status_counts = {}
        for status in OrderStatus:
            count = session.query(Order).filter(
                and_(Order.status == status, Order.created_at >= cutoff_date)
            ).count()
            status_counts[status.value] = count
        
        # Top items
        top_items = session.query(
            Order.item,
            func.sum(Order.quantity).label('total_quantity'),
            func.sum(Order.quantity * Order.price).label('total_revenue')
        ).filter(
            and_(Order.created_at >= cutoff_date, Order.status != OrderStatus.cancelled)
        ).group_by(Order.item).order_by(func.sum(Order.quantity * Order.price).desc()).limit(5).all()
        
        # Top customers
        top_customers = session.query(
            Order.customer_name,
            func.count(Order.id).label('order_count'),
            func.sum(Order.quantity * Order.price).label('total_spent')
        ).filter(
            and_(Order.created_at >= cutoff_date, Order.status != OrderStatus.cancelled)
        ).group_by(Order.customer_name).order_by(func.sum(Order.quantity * Order.price).desc()).limit(5).all()
        
        return {
            "period_days": days,
            "total_revenue": float(total_revenue),
            "orders_by_status": status_counts,
            "top_items": [{"item": item, "quantity": int(qty), "revenue": float(rev)} 
                         for item, qty, rev in top_items],
            "top_customers": [{"customer": name, "orders": int(count), "total_spent": float(spent)}
                             for name, count, spent in top_customers]
        }
        
    except Exception as e:
        return {"error": f"Error generating sales summary: {str(e)}"}
    finally:
        session.close()
