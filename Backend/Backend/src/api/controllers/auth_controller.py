from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timedelta
import jwt
# ❌ Đã xóa import generate_password_hash (Vì Service sẽ lo việc này)

# --- IMPORTS TỪ PROJECT CỦA BẠN ---
from services.auth_service import AuthService
from infrastructure.repositories.auth_repository import AuthRepository
from api.schemas.auth import RigisterUserRequestSchema, RigisterUserResponseSchema

# Khởi tạo Blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# --- KHỞI TẠO SERVICE ---
auth_repository = AuthRepository() 
auth_service = AuthService(auth_repository)

# Khởi tạo Schema
register_request = RigisterUserRequestSchema()
register_response = RigisterUserResponseSchema()

# --- HÀM HỖ TRỢ ---
def decode_auth_token(token):
    try:
        secret = current_app.config.get('SECRET_KEY') or 'super-secret-key-123'
        return jwt.decode(token, secret, algorithms=['HS256'])
    except Exception:
        return None

# =================================================================
# 1. CHECK ROUTER
# =================================================================
@auth_bp.route('/check_router', methods=['GET'])
def check_router():
    return jsonify({'message': 'Router Auth is working!'}), 200

# =================================================================
# 2. LOGIN
# =================================================================
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Vui lòng nhập Username và Password'}), 400

    print(f"📥 [LOGIN REQ] User: {username}")

    # 1. Gọi Service
    # Service sẽ tự lấy user từ DB và so sánh hash
    user = auth_service.login(username, password)
    
    # 2. Xử lý kết quả
    if not user:
        # Trả về 401 để Frontend biết mà chặn chuyển trang
        return jsonify({'error': 'Sai tài khoản hoặc mật khẩu'}), 401
    
    # 3. Tạo Token JWT
    try:
        secret = current_app.config.get('SECRET_KEY') or 'super-secret-key-123'
        
        # Lấy thông tin an toàn
        user_role = getattr(user, 'role', 'Customer') 
        user_tenant = getattr(user, 'tenant_id', None)

        payload = {
            'user_id': user.id,
            'username': user.username,
            'role': user_role,
            'tenant_id': user_tenant,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }
        
        token = jwt.encode(payload, secret, algorithm='HS256')
        if isinstance(token, bytes): token = token.decode('utf-8')
            
        # 4. Trả về kết quả thành công (200 OK)
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user_role,
                'restaurantId': user_tenant # Mapping cho Frontend dùng
            }
        }), 200
        
    except Exception as e:
        print(f"Login Error: {e}")
        return jsonify({'error': 'Lỗi tạo token'}), 500


# =================================================================
# 3. REGISTER (ĐĂNG KÝ) - ĐÃ SỬA LỖI DOUBLE HASHING
# =================================================================
@auth_bp.route('/signup', methods=['POST'])
def register():
    data = request.get_json()
    
    # 1. Validate Input
    errors = register_request.validate(data)
    if errors:
        return jsonify(errors), 400
    
    username = data.get('username')
    password = data.get('password')
    passwordconfirm = data.get('passwordconfirm')
    email = data.get('email')
    
    if password != passwordconfirm:
        return jsonify({'message': 'Mật khẩu xác nhận không khớp'}), 400

    # 2. Gọi Service Đăng Ký
    try:
        # 🔥 QUAN TRỌNG: Truyền password gốc (raw), để Service tự hash.
        # KHÔNG HASH Ở ĐÂY NỮA! (Đã xóa dòng generate_password_hash)
        new_user = auth_service.register(
            username=username,
            password=password, 
            email=email
        )
        
        if not new_user:
            # Nếu trả về None có thể do username trùng hoặc lỗi DB
            return jsonify({'message': 'Username đã tồn tại hoặc lỗi tạo User'}), 400

        # 3. Thành công -> 201 Created
        result = register_response.dump(new_user)
        return jsonify(result), 201

    except Exception as e:
        print(f"Register Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'message': 'Lỗi hệ thống khi đăng ký'}), 500


# =================================================================
# 4. GET ME
# =================================================================
@auth_bp.route('/me', methods=['GET'])
def get_me():
    auth_header = request.headers.get('Authorization')
    if not auth_header or " " not in auth_header:
        return jsonify({'message': 'Thiếu Token'}), 401
    
    token = auth_header.split(" ")[1]
    user_data = decode_auth_token(token)
    
    if not user_data:
        return jsonify({'message': 'Token hết hạn hoặc không hợp lệ'}), 401
        
    return jsonify({
        'id': user_data.get('user_id'),
        'username': user_data.get('username'),
        'role': user_data.get('role'),
        'restaurantId': user_data.get('tenant_id')
    }), 200