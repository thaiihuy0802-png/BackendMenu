from sqlalchemy import Column, Integer, String
from infrastructure.databases.base import Base 

class AuthUserModel(Base):
    # Tên bảng trong SQL Server
    __tablename__ = 'Users'

    # ========================================================
    # Cú pháp: Column('Tên_Cột_Trong_SQL', Kiểu_Dữ_Liệu, ...)
    # ========================================================

    # 1. Map 'id' (Python) -> 'UserID' (SQL)
    id = Column('UserID', Integer, primary_key=True, index=True)

    # 2. Map 'username' -> 'Username'
    username = Column('Username', String, unique=True, index=True)

    # 3. Map 'email' -> 'Email'
    email = Column('Email', String)
    
    # 4. Map 'password_hash' -> 'PasswordHash'
    # 🔥 Đây là mấu chốt: Repo dùng auth.password_hash, nên ở đây phải map vào cột PasswordHash
    password_hash = Column('PasswordHash', String)

    # ⚠️ QUAN TRỌNG: Xử lý các cột NOT NULL khác trong bảng Users
    # Nếu bảng Users yêu cầu TenantID mà bạn không khai báo ở đây, 
    # khi Insert sẽ bị lỗi "Cannot insert NULL into TenantID"
    # Tôi thêm default=1 để "chữa cháy" cho trường hợp này.
    tenant_id = Column('TenantID', Integer, default=1, nullable=True)
    fullname = Column('FullName', String, nullable=True)
    role = Column('Role', String, default='Customer')