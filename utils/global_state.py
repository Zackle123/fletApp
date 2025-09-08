class GlobalState:
	def __init__(self):
		self.user = {}
		self.cart = []

	def set_init(self):
		self.user = {} 
		self.cart = []

	def set_user(self, user_data: dict):
		self.user = user_data

	def get_user(self):
		return self.user

	def handle_cart_item(self, id):
		if id in self.cart:
			self.cart.remove(id)
		else:
			self.cart.append(id)
   
	def handle_empty_cart(self):
		self.cart = []
   
global_state = GlobalState()