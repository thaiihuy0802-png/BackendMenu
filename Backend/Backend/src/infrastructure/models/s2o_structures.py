# File: src/infrastructure/models/s2o_structures.py
from sqlalchemy import Column, String, Integer, Float, Boolean, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime

# ✅ Import chuẩn từ base.py
from infrastructure.databases.base import Base 

# 1. Bảng Nhà Hàng
class RestaurantModel(Base):
    __tablename__ = 'restaurants'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    owner_name = Column(String(255))
    email = Column(String(255), nullable=False)
    plan = Column(String(50), default='Basic')
    status = Column(String(50), default='Active')
    created_at = Column(DateTime, default=datetime.utcnow)
    config = Column(JSON, default={}) 

    # Quan hệ
    # Lưu ý: "UserModel" là string để tránh lỗi circular import nếu file chưa load
    users = relationship("UserModel", back_populates="restaurant")
    items = relationship("MenuItemModel", back_populates="restaurant")
    tables = relationship("TableModel", back_populates="restaurant")
    orders = relationship("OrderModel", back_populates="restaurant")


# 2. Bảng Menu (Món ăn) 
class MenuItemModel(Base):
    __tablename__ = 'menu_items'
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id'), nullable=False)
    
    name = Column(String(255), nullable=False)
    price = Column(Float, default=0.0)
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    category = Column(String(100)) # Món chính, Đồ uống...
    is_available = Column(Boolean, default=True)
    
    # ID Vector trong Qdrant
    vector_id = Column(String(255), nullable=True)

    restaurant = relationship("RestaurantModel", back_populates="items")

# 3. Bảng Bàn Ăn
class TableModel(Base):
    __tablename__ = 'tables'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id'), nullable=False)
    name = Column(String(50)) # Bàn 1, Bàn 2
    qr_code_link = Column(String(255))
    
    restaurant = relationship("RestaurantModel", back_populates="tables")

# 4. Bảng Đơn Hàng
class OrderModel(Base):
    __tablename__ = 'orders'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id'), nullable=False)
    table_name = Column(String(50))
    total_amount = Column(Float, default=0.0)
    status = Column(String(50), default='Pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    items = Column(JSON, default=[]) # Lưu danh sách món dạng JSON
    
    restaurant = relationship("RestaurantModel", back_populates="orders")