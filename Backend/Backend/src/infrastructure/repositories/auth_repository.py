from typing import Optional
from dotenv import load_dotenv
import traceback

# 1. Import các Interface và Model
from domain.models.iauth_repository import IAuthRepository
from domain.models.auth import Auth
from infrastructure.databases.factory_database import FactoryDatabase as db_factory

# 2. Import Model SQL (Entity của Database)
# Đảm bảo đường dẫn này đúng với project của bạn
from infrastructure.models.auth.auth_user_model import AuthUserModel

load_dotenv()

class AuthRepository(IAuthRepository):
    def __init__(self, session=None):
        # Kết nối DB
        self.session = db_factory.get_database('MSSQL').session 

    # ---------------------------------------------------------
    # HÀM 1: Lấy User (Dùng cho Login)
    # ---------------------------------------------------------
    def get_by_username(self, username: str) -> Optional[Auth]:
        try:
            # 1. Tìm trong DB (Bảng Users)
            user_model = self.session.query(AuthUserModel).filter_by(username=username).first()
            
            if not user_model:
                return None
            
            # 2. Map dữ liệu: DB (AuthUserModel) -> Domain (Auth)
            # ⚠️ LƯU Ý: Phải khớp với __init__ trong domain/models/auth.py
            return Auth(
                username=user_model.username,
                password=user_model.password_hash, # Lấy chuỗi hash
                email=user_model.email,
                
                # 🔥 HACK: Vì Model Auth của bạn bắt buộc có passwordcomfirm
                # ta truyền tạm password hash vào để không bị lỗi code.
                passwordcomfirm=user_model.password_hash 
                
                # ❌ TẠM ẨN: id và role vì Model Auth chưa có cột này
                # id=user_model.id, 
                # role=getattr(user_model, 'role', 'Customer') 
            )
        except Exception as e:
            print(f"❌ [ERROR REPO] Get User Failed: {e}")
            traceback.print_exc()
            return None

    # ---------------------------------------------------------
    # HÀM 2: Thêm User (Dùng cho Register)
    # 👇 QUAN TRỌNG: Đổi tên từ register -> add để khớp với Service
    # ---------------------------------------------------------
    def add(self, auth: Auth) -> Optional[Auth]:
        try:
            print(f"💾 [REPO] Đang lưu user: {auth.username}")

            # 3. Tạo User Model để lưu xuống SQL
            # auth.password lúc này đã là HASH (do Service làm)
            new_user = AuthUserModel(
                username=auth.username,
                email=auth.email,
                password_hash=auth.password, 
                
                # Set cứng các giá trị mặc định cho SQL Server
                role="Customer",
                tenant_id=1,
                fullname=auth.username 
            )
            
            self.session.add(new_user)
            self.session.commit()
            self.session.refresh(new_user) # Lấy lại ID tự tăng
            
            print(f"✅ [REPO] Lưu thành công ID: {new_user.id}")
            
            # Cập nhật lại ID cho domain object (nếu cần dùng sau này)
            # auth.id = new_user.id 
            
            return auth
        except Exception as e:
            self.session.rollback()
            print(f"❌ [ERROR REPO] Add Failed: {e}")
            traceback.print_exc()
            raise e # Ném lỗi ra để Service/Controller biết đường xử lý

    # ---------------------------------------------------------
    # Các hàm phụ trợ
    # ---------------------------------------------------------
    def check_exist(self, username): 
        try:
            return self.session.query(AuthUserModel).filter_by(username=username).first() is not None
        except: 
            return False
        
    # Giữ các hàm cũ nếu interface yêu cầu
    def register(self, auth): return self.add(auth) # Alias cho an toàn
    def login(self, auth): return self.get_by_username(auth.username)
    def remember_password(self): return None
    def look_account(self, Id): return True
    def un_look_account(self, course_id): pass