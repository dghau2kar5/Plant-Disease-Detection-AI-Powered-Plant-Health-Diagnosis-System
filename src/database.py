import mysql.connector
from mysql.connector import Error
import os

class Database:
    def __init__(self):
        # Cấu hình mặc định của XAMPP
        self.host = "localhost"
        self.user = "root"
        self.password = "" 
        self.database = "plant_ai_db"
        
        self.create_table()

    def connect(self):
        try:
            conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return conn
        except Error as e:
            print(f"Lỗi kết nối MySQL: {e}")
            return None

    def create_table(self):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                # Tự động tạo bảng history nếu chưa có trong phpMyAdmin
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS history (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        image_name VARCHAR(255),
                        result VARCHAR(255),
                        confidence FLOAT,
                        detection_status VARCHAR(255),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
            except Error as e:
                print(f"Lỗi tạo bảng: {e}")
            finally:
                conn.close()

    def insert_history(self, image_path, result, confidence, status):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                # Chỉ lấy tên file ảnh cho gọn (vd: la_tao_01.jpg)
                image_name = os.path.basename(image_path) 
                
                sql = "INSERT INTO history (image_name, result, confidence, detection_status) VALUES (%s, %s, %s, %s)"
                val = (image_name, result, float(confidence) if confidence else 0.0, status)
                cursor.execute(sql, val)
                conn.commit()
            except Error as e:
                print(f"Lỗi thêm dữ liệu: {e}")
            finally:
                conn.close()

    def get_history(self, limit=20):
        conn = self.connect()
        records = []
        if conn:
            try:
                # dictionary=True giúp trả về dữ liệu dạng dict thay vì tuple, dễ đọc trên giao diện
                cursor = conn.cursor(dictionary=True)
                cursor.execute(f"SELECT * FROM history ORDER BY id DESC LIMIT {limit}")
                records = cursor.fetchall()
            except Error as e:
                print(f"Lỗi lấy dữ liệu: {e}")
            finally:
                conn.close()
        return records