from flask import Blueprint, jsonify, request
from infrastructure.databases import get_db_connection

order_bp = Blueprint('order', __name__, url_prefix='/api/order')

@order_bp.route('/submit', methods=['POST'])
def create_order():
    print("\n--- [DEBUG] Đang tạo đơn hàng... ---")
    conn = None
    try:
        data = request.json
        restaurant_id = data.get('restaurantId')
        table_id = data.get('tableId')
        items = data.get('items', [])

        if not restaurant_id or not table_id or not items:
            return jsonify({"error": "Thiếu thông tin (Restaurant, Table hoặc Items)"}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        
        # ---------------------------------------------------------
        # BƯỚC 1: TẠO ORDER (Bảng Orders)
        # ---------------------------------------------------------
        create_order_sql = """
            INSERT INTO Orders (RestaurantID, TableID, OrderStatus, CreatedAt)
            OUTPUT INSERTED.OrderID
            VALUES (?, ?, 'Pending', GETDATE());
        """
        cursor.execute(create_order_sql, (restaurant_id, table_id))
        row = cursor.fetchone()
        
        if not row:
            raise Exception("Lỗi SQL: Không lấy được OrderID.")
            
        order_id = row[0]
        print(f"✅ Đã tạo OrderID: {order_id}")

        # ---------------------------------------------------------
        # BƯỚC 2: TẠO ORDER ITEMS (Bảng OrderItems)
        # ---------------------------------------------------------
        item_sql = """
            INSERT INTO OrderItems (OrderID, ItemID, Quantity, Notes)
            VALUES (?, ?, ?, ?)
        """
        
        for item in items:
            # Logic tìm ID an toàn
            item_id = item.get('id') or item.get('itemId') or item.get('menuItemId')
            quantity = item.get('quantity', 1)
            note = item.get('note', '')

            if item_id is None:
                raise Exception(f"Dữ liệu món lỗi (thiếu ID): {item}")
            
            cursor.execute(item_sql, (order_id, item_id, quantity, note))

        # ---------------------------------------------------------
        # BƯỚC 3 (MỚI): CẬP NHẬT TRẠNG THÁI BÀN -> 'Occupied'
        # ---------------------------------------------------------
        print(f"🔒 Đang khóa bàn {table_id}...")
        update_table_sql = """
            UPDATE RestaurantTables 
            SET Status = 'Occupied' 
            WHERE RestaurantID = ? AND TableID = ?
        """
        cursor.execute(update_table_sql, (restaurant_id, table_id))

        # Commit Transaction (Lưu tất cả thay đổi cùng lúc)
        conn.commit()
        
        print("🎉 Đơn hàng & Trạng thái bàn đã lưu thành công!")
        return jsonify({"message": "Order created successfully", "orderId": order_id}), 201

    except Exception as e:
        print(f"❌ LỖI: {e}")
        if conn: conn.rollback() # Hoàn tác nếu có lỗi
        return jsonify({"error": "Lỗi xử lý đơn hàng", "details": str(e)}), 500
    finally:
        if conn: conn.close()

# API GET Guest Order (Giữ nguyên logic của bạn, chỉ sửa tuple và đóng kết nối an toàn)
@order_bp.route('/guest-current', methods=['GET'])
def get_guest_current_order():
    restaurant_id = request.args.get('restaurantId')
    table_id = request.args.get('tableId')
    
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Lấy đơn gần nhất chưa thanh toán
        query_order = """
            SELECT TOP 1 OrderID, OrderStatus, CreatedAt
            FROM Orders 
            WHERE RestaurantID = ? AND TableID = ? AND OrderStatus != 'Paid'
            ORDER BY CreatedAt DESC
        """
        cursor.execute(query_order, (restaurant_id, table_id))
        order = cursor.fetchone()

        if not order:
            return jsonify([]), 200 

        # Truy cập cột theo index cho an toàn (0: ID, 1: Status...)
        order_id = order[0] 
        order_status = order[1]

        # Lấy món ăn
        query_items = """
            SELECT oi.OrderItemID, m.ItemName, oi.Quantity, m.Price, oi.Notes, m.ImageURL
            FROM OrderItems oi
            JOIN MenuItems m ON oi.ItemID = m.ItemID
            WHERE oi.OrderID = ?
        """
        cursor.execute(query_items, (order_id,))
        rows = cursor.fetchall()

        items = []
        for row in rows:
            items.append({
                "id": row[0],
                "name": row[1],
                "quantity": row[2],
                "price": float(row[3]) if row[3] else 0,
                "note": row[4],
                "image": row[5],
                "status": order_status # Trạng thái chung của đơn hàng
            })

        return jsonify(items), 200
    except Exception as e:
        print(f"Error getting order: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        if conn: conn.close()