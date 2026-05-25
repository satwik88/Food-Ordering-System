from decimal import Decimal

from models.order import Order, OrderStatus
from models.user import User
from repositories.order_repository import OrderRepository
from services.menu_service import MenuService


class CartLine:
    def __init__(self, menu_item_id: int, name: str, quantity: int, unit_price: Decimal) -> None:
        self.menu_item_id = menu_item_id
        self.name = name
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity


class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        menu_service: MenuService,
    ) -> None:
        self._orders = order_repo
        self._menu = menu_service
        self._cart: dict[int, CartLine] = {}

    def clear_cart(self) -> None:
        self._cart.clear()

    def add_to_cart(self, menu_item_id: int, quantity: int) -> None:
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")
        item = self._menu.get_item(menu_item_id)
        if menu_item_id in self._cart:
            self._cart[menu_item_id].quantity += quantity
        else:
            self._cart[menu_item_id] = CartLine(
                item.id, item.name, quantity, item.price
            )

    def remove_from_cart(self, menu_item_id: int) -> None:
        if menu_item_id not in self._cart:
            raise ValueError("Item not in cart.")
        del self._cart[menu_item_id]

    def view_cart(self) -> list[CartLine]:
        return list(self._cart.values())

    @property
    def cart_total(self) -> Decimal:
        return sum(line.subtotal for line in self._cart.values())

    def place_order(self, user: User) -> Order:
        if not self._cart:
            raise ValueError("Cart is empty. Add items before placing an order.")

        lines = [
            (line.menu_item_id, line.quantity, line.unit_price)
            for line in self._cart.values()
        ]
        order = self._orders.create_with_items(user.id, lines)
        self.clear_cart()
        return order

    def get_order_history(
        self, user: User, status: OrderStatus | None = None
    ) -> list[Order]:
        return self._orders.find_by_user(user.id, status)

    def get_order(self, user: User, order_id: int) -> Order:
        order = self._orders.find_by_user_and_id(user.id, order_id)
        if not order:
            raise ValueError(f"Order #{order_id} not found.")
        return order

    def cancel_order(self, user: User, order_id: int) -> Order:
        order = self.get_order(user, order_id)
        if not order.status.can_transition_to(OrderStatus.CANCELLED):
            raise ValueError(
                f"Order #{order_id} cannot be cancelled (status: {order.status.label})."
            )
        updated = self._orders.update_status(order_id, OrderStatus.CANCELLED)
        if not updated:
            raise ValueError(f"Order #{order_id} not found.")
        return updated

    def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        """Staff/kitchen: advance order through the status workflow."""
        order = self._orders.find_by_id(order_id)
        if not order:
            raise ValueError(f"Order #{order_id} not found.")
        if not order.status.can_transition_to(new_status):
            raise ValueError(
                f"Cannot change order #{order_id} from {order.status.label} "
                f"to {new_status.label}."
            )
        updated = self._orders.update_status(order_id, new_status)
        if not updated:
            raise ValueError(f"Order #{order_id} not found.")
        return updated

    @staticmethod
    def status_help(current: OrderStatus) -> str:
        allowed = [
            s for s in OrderStatus.all_values() if current.can_transition_to(s)
        ]
        if not allowed:
            return "No further status changes available."
        names = ", ".join(s.label for s in allowed)
        return f"Next possible statuses: {names}"
