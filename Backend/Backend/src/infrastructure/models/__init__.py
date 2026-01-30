# File: src/infrastructure/models/__init__.py

# 1. Import các model từ s2o_structures (TRỪ UserModel ra)
from .s2o_structures import RestaurantModel, MenuItemModel, TableModel, OrderModel

# 2. Import UserModel từ file riêng của nó (để tránh lỗi không tìm thấy)
from .user_model import UserModel 

# 3. Các import khác giữ nguyên (nếu có)
# from .todo_model import TodoModel ...