from models.menu_item import MenuItem
from repositories.menu_repository import MenuRepository


class MenuService:
    def __init__(self, menu_repo: MenuRepository) -> None:
        self._menu = menu_repo

    def browse_all(self) -> list[MenuItem]:
        return self._menu.find_all_available()

    def browse_by_category(self, category: str) -> list[MenuItem]:
        items = self._menu.find_by_category(category)
        if not items:
            raise ValueError(f"No items found in category '{category}'.")
        return items

    def get_categories(self) -> list[str]:
        return self._menu.get_categories()

    def get_item(self, item_id: int) -> MenuItem:
        item = self._menu.find_by_id(item_id)
        if not item or not item.available:
            raise ValueError(f"Menu item #{item_id} is not available.")
        return item
