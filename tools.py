import requests

BASE_URL = "http://127.0.0.1:8000"


def _call(method: str, path: str, **kwargs) -> list | dict:
    """Send a request to the backend and return JSON, or {"error": ...} on failure."""
    try:
        response = requests.request(method, f"{BASE_URL}{path}", timeout=10, **kwargs)
    except requests.RequestException:
        return {"error": "The store backend is unreachable right now."}
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        return {"error": detail}
    return response.json()


def search_products(
    keyword: str = "", category_id: int = 0, in_stock_only: bool = False
) -> list | dict:
    """Search the store's products by name and/or category.

    Use this before quoting any price or stock number to the customer.

    Args:
        keyword: Part of the product name to search for. Empty means no name filter.
        category_id: Only return products in this category. 0 means all categories.
        in_stock_only: If True, hide products whose stock is 0.

    Returns:
        A list of products, each with id, name, description, price, stock, category_id.
    """
    params = {"in_stock_only": in_stock_only}
    if keyword:
        params["search"] = keyword  # the backend calls this parameter "search"
    if category_id:
        params["category_id"] = category_id
    return _call("GET", "/products", params=params)


def list_categories() -> list | dict:
    """List all product categories in the store.

    Use this when the customer asks what the store sells or wants to browse.

    Returns:
        A list of categories, each with its id and name.
    """
    return _call("GET", "/categories")


def get_product_details(product_id: int) -> dict:
    """Get the full details of one product: description, price, and current stock.

    Args:
        product_id: The numeric id of the product (from search_products).

    Returns:
        The product's details, or an error if no product has this id.
    """
    return _call("GET", f"/products/{product_id}")


def get_customer_cart(customer_name: str) -> dict:
    """Show the items currently in a customer's shopping cart and the total.

    Args:
        customer_name: The customer's WhatsApp ID (phone number).

    Returns:
        The cart's items and total, or an error.
    """
    return _call("GET", f"/cart/{customer_name}")

def add_item_to_cart(customer_name: str, product_id: int, quantity: int = 1) -> dict:
    """Add a product to a customer's cart.

    Only call this after confirming the product exists and is in stock.

    Args:
        customer_name: The customer's WhatsApp ID (phone number).
        product_id: The numeric id of the product to add.
        quantity: How many units to add. Defaults to 1.

    Returns:
        The updated cart item, or an error (e.g. product not found or not enough stock).
    """
    body = {
        "customer_name": customer_name,
        "product_id": product_id,
        "quantity": quantity,
    }
    return _call("POST", "/cart/items", json=body)


def remove_cart_item(item_id: int) -> dict:
    """Remove one line from the shopping cart.

    Args:
        item_id: The cart line id (the "id" of an entry in the cart's items,
            NOT the product id).

    Returns:
        A confirmation, or an error if the line does not exist.
    """
    return _call("DELETE", f"/cart/items/{item_id}")


def clear_customer_cart(customer_name: str) -> dict:
    """Remove every item from a customer's cart so they can start over.

    Args:
        customer_name: The customer's WhatsApp ID (phone number).

    Returns:
        A confirmation, or an error.
    """
    return _call("DELETE", f"/cart/{customer_name}")

def checkout_cart(customer_name: str, shipping_address: str) -> dict:
    """Place an order from the customer's cart and deduct the stock.

    Only call this when the customer has clearly asked to check out
    and has provided a shipping address.

    Args:
        customer_name: The customer's WhatsApp ID (phone number).
        shipping_address: The delivery address given by the customer.

    Returns:
        The created order (with its order id and total), or an error
        (e.g. the cart is empty).
    """
    body = {"customer_name": customer_name, "shipping_address": shipping_address}
    return _call("POST", "/orders/checkout", json=body)


def track_order(order_id: int) -> dict:
    """Get the current status of an order.

    Args:
        order_id: The numeric order id given to the customer at checkout.

    Returns:
        The order details and status, or an error if the order does not exist.
    """
    return _call("GET", f"/orders/{order_id}")


def cancel_order(order_id: int) -> dict:
    """Cancel an active order and return its items to stock.

    Args:
        order_id: The numeric order id to cancel.

    Returns:
        A confirmation, or an error (e.g. already cancelled).
    """
    return _call("PUT", f"/orders/{order_id}/cancel")
if __name__ == "__main__":
    user = "test-user"
    print("stock start:", get_product_details(1)["stock"])
    add_item_to_cart(user, 1, 2)
    order = checkout_cart(user, "Cairo - Maadi")
    print("stock after checkout:", get_product_details(1)["stock"])
    cancel_order(order["id"])
    print("stock after 1st cancel:", get_product_details(1)["stock"])
    cancel_order(order["id"])
    print("stock after 2nd cancel:", get_product_details(1)["stock"])