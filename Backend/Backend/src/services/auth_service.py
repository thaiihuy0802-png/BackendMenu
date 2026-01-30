from typing import Optional
from werkzeug.security import generate_password_hash, check_password_hash
import traceback 
# Import Auth model
from domain.models.auth import Auth 

class AuthService:
    def __init__(self, repository):
        self.repository = repository

    def register(self, username, password, email):
        print(f"🚀 [SERVICE] Đăng ký User mới: {username}")
        
        # 1. Kiểm tra user tồn tại
        if self.repository.check_exist(username):
            print(f"⚠️ [SERVICE] Username '{username}' đã tồn tại!")
            return None
        
        # 2. Mã hóa mật khẩu
        hashed_password = generate_password_hash(password)
        
        # 3. Tạo đối tượng Domain Auth
        # ❌ ĐÃ XÓA: role="Customer" (Nguyên nhân gây lỗi 500)
        # ⚠️ LƯU Ý: Kiểm tra file models/auth.py xem tên cột là 'password' hay 'password_hash'.
        # Ở đây mình để 'password' theo code của bạn. Nếu lỗi, hãy đổi thành password_hash=hashed_password
        try:
            auth = Auth(
                username=username,
                password=hashed_password, 
                email=email,
                passwordcomfirm=password
            )
        except TypeError as e:
            print(f"❌ [MODEL ERROR] Model Auth không khớp: {e}")
            return None
        
        # 4. Gọi Repo lưu vào DB
        # Sửa .register() thành .add() cho khớp với Repository chuẩn
        return self.repository.add(auth)

    def login(self, username, password):
        print(f"🚀 [SERVICE] Đang đăng nhập: {username}")
        try:
            # 1. Gọi Repo lấy thông tin User từ DB
            user = self.repository.get_by_username(username)
            
            # 2. Kiểm tra User có tồn tại không
            if not user:
                print("❌ [SERVICE] User không tìm thấy trong DB")
                return None

            # 3. So sánh mật khẩu
            # Lưu ý: user.password là hash trong DB
            if check_password_hash(user.password, password):
                print("✅ [SERVICE] Mật khẩu chính xác!")
                return user
            else:
                print("❌ [SERVICE] Mật khẩu SAI!")
                return None
                
        except Exception as e:
            print(f"💥 [SERVICE CRASH] Lỗi Login: {e}")
            traceback.print_exc() 
            return None

    # Các hàm phụ
    def check_exist(self, username): 
        return self.repository.check_exist(username)