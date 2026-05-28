class Toy:
    def __init__(self, id, name, category, description, manufacturer, supplier,
                 price, unit, stock, discount, image_path):
        self._id = id
        self._name = name
        self._category = category
        self._description = description
        self._manufacturer = manufacturer
        self._supplier = supplier
        self._price = price
        self._unit = unit
        self._stock = stock
        self._discount = discount
        self._image_path = image_path

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name
    @name.setter
    def name(self, value):
        self._name = value

    @property
    def category(self):
        return self._category
    @category.setter
    def category(self, value):
        self._category = value

    @property
    def description(self):
        return self._description
    @description.setter
    def description(self, value):
        self._description = value

    @property
    def manufacturer(self):
        return self._manufacturer
    @manufacturer.setter
    def manufacturer(self, value):
        self._manufacturer = value

    @property
    def supplier(self):
        return self._supplier
    @supplier.setter
    def supplier(self, value):
        self._supplier = value

    @property
    def price(self):
        return self._price
    @price.setter
    def price(self, value):
        self._price = value

    @property
    def unit(self):
        return self._unit
    @unit.setter
    def unit(self, value):
        self._unit = value

    @property
    def stock(self):
        return self._stock
    @stock.setter
    def stock(self, value):
        self._stock = value

    @property
    def discount(self):
        return self._discount
    @discount.setter
    def discount(self, value):
        self._discount = value

    @property
    def image_path(self):
        return self._image_path
    @image_path.setter
    def image_path(self, value):
        self._image_path = value

    def get_discounted_price(self):
        if self.discount > 0:
            return round(self.price * (1 - self.discount / 100), 2)
        return self.price


class User:
    def __init__(self, id, login, password, full_name, role):
        self._id = id
        self._login = login
        self._password = password
        self._full_name = full_name
        self._role = role

    @property
    def id(self):
        return self._id
    @property
    def login(self):
        return self._login
    @property
    def password(self):
        return self._password
    @property
    def full_name(self):
        return self._full_name
    @property
    def role(self):
        return self._role


class Order:
    def __init__(self, id, toy_id, user_id, status, address, order_date, delivery_date):
        self._id = id
        self._toy_id = toy_id
        self._user_id = user_id
        self._status = status
        self._address = address
        self._order_date = order_date
        self._delivery_date = delivery_date

    @property
    def id(self):
        return self._id
    @property
    def toy_id(self):
        return self._toy_id
    @property
    def user_id(self):
        return self._user_id
    @property
    def status(self):
        return self._status
    @property
    def address(self):
        return self._address
    @property
    def order_date(self):
        return self._order_date
    @property
    def delivery_date(self):
        return self._delivery_date