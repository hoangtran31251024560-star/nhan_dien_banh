from config import MENU_PRICES, DISPLAY_NAMES


class CartManager:

    def __init__(self):
        self._cart: dict[str, int] = {}
        self._prices = MENU_PRICES
        self._observers: list = []

    def subscribe(self, callback):
        self._observers.append(callback)

    def _notify(self):
        for cb in self._observers:
            cb()

    def add(self, item_name: str, quantity: int = 1):
        if item_name not in self._prices:
            return False
        self._cart[item_name] = self._cart.get(item_name, 0) + quantity
        self._notify()
        return True

    def remove_one(self, item_name: str):
        if item_name in self._cart:
            self._cart[item_name] -= 1
            if self._cart[item_name] <= 0:
                del self._cart[item_name]
            self._notify()

    def remove_all(self, item_name: str):
        if item_name in self._cart:
            del self._cart[item_name]
            self._notify()

    def clear(self):
        self._cart.clear()
        self._notify()

    @property
    def items(self) -> dict:
        return dict(self._cart)

    @property
    def is_empty(self) -> bool:
        return len(self._cart) == 0

    @property
    def total(self) -> int:
        return sum(self._prices[item] * qty for item, qty in self._cart.items())

    def get_price(self, item_name: str) -> int:
        return self._prices.get(item_name, 0)

    def get_lines(self) -> list[str]:
        lines = []
        for item, qty in self._cart.items():
            price       = self._prices[item] * qty
            display     = DISPLAY_NAMES.get(item, item)
            lines.append(f"{display}  x{qty}   {price:,} d")
        return lines
