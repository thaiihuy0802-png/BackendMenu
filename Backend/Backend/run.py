# File: run.py (Nằm ở thư mục gốc)
import sys
import os

# Thêm đường dẫn src vào hệ thống
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.app import create_app

app = create_app()

if __name__ == "__main__":
    # Chạy server ở cổng 5000, chế độ debug để dễ sửa lỗi
    app.run(host='0.0.0.0', port=5000, debug=True)