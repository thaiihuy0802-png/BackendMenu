from flask import Flask, jsonify
from api.swagger import spec
from api.controllers.todo_controller import bp as todo_bp
from api.controllers.auth_controller import auth_bp as auth_bp
from api.controllers.menu_controller import menu_bp
from api.controllers.order_controller import order_bp 
from flask_cors import CORS

# 1. IMPORT TABLE CONTROLLER (BẮT BUỘC)
from api.controllers.table_controller import table_bp # <--- THÊM DÒNG NÀY

from api.middleware import middleware
from infrastructure.databases import init_db
from flask_swagger_ui import get_swaggerui_blueprint
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    
    # Bật CORS cho phép mọi nguồn (Dùng cho development)
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # --- ĐĂNG KÝ BLUEPRINT ---
    app.register_blueprint(todo_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(order_bp) 

    # 2. ĐĂNG KÝ TABLE BLUEPRINT VÀO APP
    app.register_blueprint(table_bp) # <--- THÊM DÒNG NÀY (Quan trọng nhất)

    # --- Cấu hình Swagger UI ---
    SWAGGER_URL = '/docs'
    API_URL = '/swagger.json'
    swaggerui_blueprint = get_swaggerui_blueprint(
        SWAGGER_URL,
        API_URL,
        config={'app_name': "Todo API"}
    )
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

    # --- Khởi tạo Database ---
    try:
        init_db(app)
    except Exception as e:
        print(f"Error initializing database: {e}")

    middleware(app)

    # --- Cấu hình Authorize cho Swagger ---
    try:
        spec.components.security_scheme("bearerAuth", {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Nhập: Bearer <token>"
        })
    except Exception:
        pass 

    # --- Đăng ký path cho Swagger ---
    with app.test_request_context():
        for rule in app.url_map.iter_rules():
            # 3. THÊM 'table.' VÀO DANH SÁCH ĐỂ HIỆN LÊN SWAGGER
            if rule.endpoint.startswith(('todo.', 'auth.', 'menu.', 'order.', 'table.')): # <--- THÊM 'table.'
                view_func = app.view_functions[rule.endpoint]
                try:
                    spec.path(view=view_func)
                except Exception:
                    pass 
            
    @app.route("/swagger.json")
    def swagger_json():
        return jsonify(spec.to_dict())
    
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    @app.route('/')
    def home():
        return "Backend SmartRestaurant is running!"

    # --- DEBUG: IN RA URL KHI KHỞI ĐỘNG ---
    # Giúp bạn biết chắc chắn API đã được nạp hay chưa
    print("\n🔥 CÁC API ĐÃ SẴN SÀNG:")
    for rule in app.url_map.iter_rules():
        if 'api/table' in str(rule):
            print(f"✅ {rule}")
    print("---------------------------------\n")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)