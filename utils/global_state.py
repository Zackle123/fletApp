class GlobalState:
    def __init__(self):
        self.user = {}
        # Korpa sada čuva količine po ID-ju: { product_id: qty }
        self.cart = {}

    def set_init(self):
        self.user = {}
        self.cart = {}

    def set_user(self, user_data: dict):
        self.user = user_data

    def get_user(self):
        return self.user

    # ---------- Nova API za količine ----------
    def add_to_cart(self, id: int):
        """Dodaj 1 komad proizvoda u korpu."""
        self.cart[id] = self.cart.get(id, 0) + 1

    def remove_one_from_cart(self, id: int):
        """Ukloni 1 komad proizvoda iz korpe (ako qty padne na 0, briše item)."""
        if id in self.cart:
            if self.cart[id] > 1:
                self.cart[id] -= 1
            else:
                del self.cart[id]

    def remove_item(self, id: int):
        """Potpuno ukloni proizvod iz korpe (bez obzira na qty)."""
        if id in self.cart:
            del self.cart[id]

    def cart_count(self) -> int:
        """Ukupan broj komada u korpi (suma qty vrednosti)."""
        return sum(self.cart.values())

    def get_cart_ids(self):
        """Lista ID-jeva u korpi (bez duplikata)."""
        return list(self.cart.keys())

    def get_cart_map(self):
        """Mapa {id: qty}."""
        return dict(self.cart)

    # ---------- Kompatibilno sa postojećim pozivima ----------
    def handle_cart_item(self, id: int):
        """
        Toggle ponašanje kao ranije:
        - ako nema u korpi -> dodaj 1 komad
        - ako ima u korpi -> potpuno ukloni
        """
        if id in self.cart:
            del self.cart[id]
        else:
            self.cart[id] = 1

    def handle_empty_cart(self):
        self.cart = {}


global_state = GlobalState()
