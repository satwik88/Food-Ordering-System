from decimal import Decimal
from typing import Optional

from database.connection import DatabaseConnection
from models.menu_item import MenuItem
from models.order import Order, OrderStatus
from models.user import User
from repositories.menu_repository import MenuRepository
from repositories.order_repository import OrderRepository
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from services.menu_service import MenuService
from services.order_service import OrderService, CartLine


class FoodOrderingCLI:
    """CLI front-end for the food ordering system."""

    def __init__(self) -> None:
        db = DatabaseConnection()
        user_repo = UserRepository(db)
        menu_repo = MenuRepository(db)
        order_repo = OrderRepository(db)

        self._auth = AuthService(user_repo)
        self._menu = MenuService(menu_repo)
        self._orders = OrderService(order_repo, self._menu)
        self._current_user: Optional[User] = None

    def run(self) -> None:
        self._print_banner()
        while True:
            try:
                if self._current_user is None:
                    self._guest_menu()
                else:
                    self._main_menu()
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as exc:
                print(f"\n  Error: {exc}\n")

    def _print_banner(self) -> None:
        print()
        print("=" * 50)
        print("       FOOD ORDERING SYSTEM")
        print("=" * 50)
        print()

    def _prompt(self, label: str) -> str:
        return input(f"  {label}: ").strip()

    def _pause(self) -> None:
        input("\n  Press Enter to continue...")

    def _guest_menu(self) -> None:
        print("\n--- Welcome ---")
        print("  1. Login")
        print("  2. Register")
        print("  0. Exit")
        choice = self._prompt("Choice")

        if choice == "1":
            self._do_login()
        elif choice == "2":
            self._do_register()
        elif choice == "0":
            raise KeyboardInterrupt
        else:
            print("  Invalid choice.")

    def _main_menu(self) -> None:
        user = self._current_user
        print(f"\n--- Hello, {user.username}! ---")
        print("  1. Browse full menu")
        print("  2. Browse by category")
        print("  3. Add item to cart")
        print("  4. View cart")
        print("  5. Remove from cart")
        print("  6. Place order")
        print("  7. Order history")
        print("  8. Track order status")
        print("  9. Cancel order")
        print(" 10. Kitchen — update order status")
        print(" 11. Logout")
        print("  0. Exit")
        choice = self._prompt("Choice")

        actions = {
            "1": self._browse_all,
            "2": self._browse_category,
            "3": self._add_to_cart,
            "4": self._view_cart,
            "5": self._remove_from_cart,
            "6": self._place_order,
            "7": self._order_history,
            "8": self._track_order_status,
            "9": self._cancel_order,
            "10": self._kitchen_update_status,
            "11": self._logout,
            "0": lambda: (_ for _ in ()).throw(KeyboardInterrupt),
        }
        action = actions.get(choice)
        if action:
            action()
        else:
            print("  Invalid choice.")

    def _do_register(self) -> None:
        print("\n--- Register ---")
        username = self._prompt("Username")
        email = self._prompt("Email")
        password = self._prompt("Password")
        user = self._auth.register(username, email, password)
        self._current_user = user
        print(f"\n  Account created. Welcome, {user.username}!")
        self._pause()

    def _do_login(self) -> None:
        print("\n--- Login ---")
        username = self._prompt("Username")
        password = self._prompt("Password")
        self._current_user = self._auth.login(username, password)
        print(f"\n  Logged in as {self._current_user.username}.")
        self._pause()

    def _logout(self) -> None:
        self._orders.clear_cart()
        self._current_user = None
        print("\n  Logged out.")

    def _browse_all(self) -> None:
        items = self._menu.browse_all()
        self._display_menu(items)
        self._pause()

    def _browse_category(self) -> None:
        categories = self._menu.get_categories()
        if not categories:
            print("\n  No categories available.")
            return
        print("\n--- Categories ---")
        for i, cat in enumerate(categories, 1):
            print(f"  {i}. {cat}")
        raw = self._prompt("Category number")
        try:
            idx = int(raw) - 1
            category = categories[idx]
        except (ValueError, IndexError):
            print("  Invalid category.")
            return
        items = self._menu.browse_by_category(category)
        self._display_menu(items)
        self._pause()

    def _display_menu(self, items: list[MenuItem]) -> None:
        if not items:
            print("\n  No items to display.")
            return
        print()
        current_cat = None
        for item in items:
            if item.category != current_cat:
                current_cat = item.category
                print(f"\n  [{current_cat}]")
            print(f"    #{item.id:<3} {item.name:<28} ${item.price:>6.2f}")
            if item.description:
                print(f"         {item.description}")

    def _add_to_cart(self) -> None:
        item_id_raw = self._prompt("Menu item ID")
        qty_raw = self._prompt("Quantity")
        try:
            item_id = int(item_id_raw)
            quantity = int(qty_raw)
        except ValueError:
            print("  Invalid ID or quantity.")
            return
        self._orders.add_to_cart(item_id, quantity)
        print(f"\n  Added item #{item_id} (qty {quantity}) to cart.")
        self._pause()

    def _view_cart(self) -> None:
        lines = self._orders.view_cart()
        self._display_cart(lines, self._orders.cart_total)
        self._pause()

    def _remove_from_cart(self) -> None:
        if not self._orders.view_cart():
            print("\n  Cart is empty.")
            return
        self._display_cart(self._orders.view_cart(), self._orders.cart_total)
        item_id_raw = self._prompt("Item ID to remove")
        try:
            self._orders.remove_from_cart(int(item_id_raw))
            print("  Item removed.")
        except ValueError as exc:
            print(f"  {exc}")
        self._pause()

    def _place_order(self) -> None:
        lines = self._orders.view_cart()
        if not lines:
            print("\n  Cart is empty.")
            self._pause()
            return
        self._display_cart(lines, self._orders.cart_total)
        confirm = self._prompt("Confirm order? (y/n)").lower()
        if confirm != "y":
            print("  Order cancelled.")
            self._pause()
            return
        order = self._orders.place_order(self._current_user)
        print(f"\n  Order #{order.id} placed successfully!")
        print(f"  Status: {order.status.label}")
        print(f"  Total: ${order.total_amount:.2f}")
        self._pause()

    def _order_history(self) -> None:
        print("\n--- Filter ---")
        print("  0. All orders")
        for i, status in enumerate(OrderStatus.all_values(), 1):
            print(f"  {i}. {status.label} only")
        raw = self._prompt("Filter choice")
        status_filter: OrderStatus | None = None
        try:
            idx = int(raw)
            if idx > 0:
                status_filter = OrderStatus.all_values()[idx - 1]
        except (ValueError, IndexError):
            print("  Invalid filter.")
            return

        orders = self._orders.get_order_history(self._current_user, status_filter)
        if not orders:
            print("\n  No orders found.")
            self._pause()
            return
        label = status_filter.label if status_filter else "All"
        print(f"\n--- Order History ({label}) ---")
        for order in orders:
            self._display_order(order)
        self._pause()

    def _track_order_status(self) -> None:
        order_id = self._read_order_id()
        if order_id is None:
            return
        order = self._orders.get_order(self._current_user, order_id)
        print(f"\n--- Order #{order.id} Status ---")
        print(f"  Status : {order.status.label}")
        print(f"  Total  : ${order.total_amount:.2f}")
        print(f"  {self._orders.status_help(order.status)}")
        self._display_order(order)
        self._pause()

    def _cancel_order(self) -> None:
        order_id = self._read_order_id()
        if order_id is None:
            return
        try:
            order = self._orders.get_order(self._current_user, order_id)
        except ValueError as exc:
            print(f"\n  {exc}")
            self._pause()
            return
        print(f"\n  Order #{order.id} — current status: {order.status.label}")
        confirm = self._prompt("Cancel this order? (y/n)").lower()
        if confirm != "y":
            print("  Cancellation aborted.")
            self._pause()
            return
        try:
            updated = self._orders.cancel_order(self._current_user, order_id)
            print(f"\n  Order #{updated.id} cancelled.")
        except ValueError as exc:
            print(f"\n  {exc}")
        self._pause()

    def _kitchen_update_status(self) -> None:
        print("\n--- Kitchen / Staff ---")
        order_id_raw = self._prompt("Order ID")
        try:
            order_id = int(order_id_raw)
        except ValueError:
            print("  Invalid order ID.")
            return

        print("\n  Set new status:")
        statuses = [
            OrderStatus.CONFIRMED,
            OrderStatus.COMPLETED,
            OrderStatus.CANCELLED,
        ]
        for i, status in enumerate(statuses, 1):
            print(f"  {i}. {status.label}")
        raw = self._prompt("Status choice")
        try:
            new_status = statuses[int(raw) - 1]
        except (ValueError, IndexError):
            print("  Invalid status choice.")
            return

        try:
            updated = self._orders.update_status(order_id, new_status)
            print(
                f"\n  Order #{updated.id} updated to {updated.status.label}."
            )
        except ValueError as exc:
            print(f"\n  {exc}")
        self._pause()

    def _read_order_id(self) -> int | None:
        raw = self._prompt("Order ID")
        try:
            return int(raw)
        except ValueError:
            print("  Invalid order ID.")
            return None

    @staticmethod
    def _display_cart(lines: list[CartLine], total: Decimal) -> None:
        print("\n--- Your Cart ---")
        if not lines:
            print("  (empty)")
            return
        for line in lines:
            print(
                f"  #{line.menu_item_id:<3} {line.name:<24} "
                f"x{line.quantity:<2} ${line.subtotal:>7.2f}"
            )
        print(f"\n  Total: ${total:.2f}")

    @staticmethod
    def _display_order(order: Order) -> None:
        created = order.created_at.strftime("%Y-%m-%d %H:%M") if order.created_at else "—"
        print(f"\n  Order #{order.id}  |  {order.status.label}  |  {created}")
        print(f"  Total: ${order.total_amount:.2f}")
        for item in order.items:
            name = item.item_name or f"Item #{item.menu_item_id}"
            print(
                f"    - {name} x{item.quantity} @ ${item.unit_price:.2f} "
                f"= ${item.subtotal:.2f}"
            )
