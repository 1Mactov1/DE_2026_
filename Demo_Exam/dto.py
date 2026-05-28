class ToyDTO:
    def __init__(self, id, name, category, price, stock, discount, image_path):
        self.id = id
        self.name = name
        self.category = category
        self.price = price
        self.stock = stock
        self.discount = discount
        self.image_path = image_path

class UserDTO:
    def __init__(self, id, login, full_name, role):
        self.id = id
        self.login = login
        self.full_name = full_name
        self.role = role

class OrderDTO:
    def __init__(self, id, toy_id, status, address, order_date):
        self.id = id
        self.toy_id = toy_id
        self.status = status
        self.address = address
        self.order_date = order_date