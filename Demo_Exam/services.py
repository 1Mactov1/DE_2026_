import os
import hashlib
from PIL import Image
from repository import UserRepository, ToyRepository

class UserService:
    def __init__(self, db_path):
        self.user_repo = UserRepository(db_path)

    def authenticate(self, login, password):
        user = self.user_repo.get_by_login(login)
        if user and user.password == hashlib.md5(password.encode()).hexdigest():
            return user
        return None

    def get_user_by_login(self, login):
        return self.user_repo.get_by_login(login)

    def register(self, login, password, full_name, role='client'):
        # Хэшируем пароль
        password_hash = hashlib.md5(password.encode()).hexdigest()
        from models import User
        user = User(id=None, login=login, password=password_hash,
                    full_name=full_name, role=role)
        self.user_repo.add(user)
        return user

class ToyService:
    def __init__(self, db_path, upload_folder):
        self.toy_repo = ToyRepository(db_path)
        self.upload_folder = upload_folder
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)

    def save_image(self, file):
        filename = hashlib.md5(file.filename.encode()).hexdigest() + '.jpg'
        filepath = os.path.join(self.upload_folder, filename)
        img = Image.open(file)
        img = img.resize((300, 200), Image.Resampling.LANCZOS)
        img.save(filepath)
        return filepath