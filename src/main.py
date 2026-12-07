import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageDraw
import os
from database import Database
from predictor import Predictor

# Chuyển sang giao diện Sáng, thanh lịch và hiện đại
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class PlantAIApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PLANT AI - Hệ Thống Phân Tích Bệnh Cây Trồng")
        self.geometry("1100x750")
        self.configure(fg_color="#F3F4F6") # Nền xám sáng cực kỳ sang trọng

        self.grid_columnconfigure(0, weight=6)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)

        self.current_image_path = None
        self.original_pil_image = None
        self.display_image = None

        self.db = Database()
        print("Đang tải AI Model, vui lòng đợi...")
        self.predictor = Predictor()

        self.setup_left_frame()
        self.setup_right_frame()

    def setup_left_frame(self):
        self.left_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#FFFFFF", border_width=1, border_color="#E5E7EB")
        self.left_frame.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="nsew")
        
        self.canvas = tk.Canvas(self.left_frame, width=600, height=500, bg="#FFFFFF", highlightthickness=0)
        self.canvas.pack(pady=20, padx=20, expand=True)
        
        self.placeholder_text = self.canvas.create_text(300, 250, text="Chưa có ảnh nào được chọn\n\nVui lòng bấm 'Chọn ảnh' bên phải", 
                                                        fill="#9CA3AF", font=("Segoe UI", 16), justify="center")

    def setup_right_frame(self):
        self.right_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#FFFFFF", border_width=1, border_color="#E5E7EB")
        self.right_frame.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")
        
        self.title_label = ctk.CTkLabel(self.right_frame, text="PLANT AI", font=("Segoe UI", 32, "bold"), text_color="#059669")
        self.title_label.pack(pady=(30, 20))

        # --- Khu vực nút bấm ---
        btn_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20)

        self.btn_select = ctk.CTkButton(btn_frame, text="📁 Chọn ảnh", command=self.select_image, font=("Segoe UI", 15, "bold"), height=40, fg_color="#3B82F6", hover_color="#2563EB")
        self.btn_select.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.btn_predict = ctk.CTkButton(btn_frame, text="🔍 Phân tích", command=self.process_image, font=("Segoe UI", 15, "bold"), height=40, fg_color="#10B981", hover_color="#059669")
        self.btn_predict.pack(side="right", fill="x", expand=True, padx=(5, 0))

        self.btn_history = ctk.CTkButton(self.right_frame, text="🕒 Lịch sử phân tích", command=self.show_history, font=("Segoe UI", 14), height=35, fg_color="#6B7280", hover_color="#4B5563")
        self.btn_history.pack(pady=15, padx=20, fill="x")

        # --- Khu vực kết quả chi tiết ---
        self.lbl_status = ctk.CTkLabel(self.right_frame, text="Trạng thái: Đang chờ...", font=("Segoe UI", 14, "italic"), text_color="#6B7280")
        self.lbl_status.pack(pady=(10, 5))

        # Khung chứa text hiển thị nguyên nhân
        self.result_box = ctk.CTkTextbox(self.right_frame, font=("Segoe UI", 14), fg_color="#F9FAFB", text_color="#1F2937", border_width=1, border_color="#E5E7EB")
        self.result_box.pack(pady=10, padx=20, fill="both", expand=True)
        self.result_box.insert("0.0", "KẾT QUẢ CHUẨN ĐOÁN:\n\nKết quả sẽ hiển thị tại đây sau khi AI phân tích ảnh.")
        self.result_box.configure(state="disabled")

    def select_image(self):
        file_path = filedialog.askopenfilename(title="Chọn ảnh", filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if file_path:
            self.current_image_path = file_path
            self.canvas.delete("all")
            
            self.original_pil_image = Image.open(file_path).convert("RGB")
            
            # Tính toán tỷ lệ để ảnh vừa khít Canvas mà không bị méo
            canvas_w, canvas_h = 600, 500
            img_w, img_h = self.original_pil_image.size
            ratio = min(canvas_w/img_w, canvas_h/img_h)
            new_size = (int(img_w * ratio), int(img_h * ratio))
            
            self.display_image = self.original_pil_image.resize(new_size, Image.LANCZOS)
            self.tk_image = ImageTk.PhotoImage(self.display_image)
            
            # Căn giữa ảnh trên Canvas
            x_center = (canvas_w - new_size[0]) // 2
            y_center = (canvas_h - new_size[1]) // 2
            self.canvas.create_image(x_center, y_center, anchor="nw", image=self.tk_image)
            
            self.lbl_status.configure(text="Trạng thái: Đã tải ảnh. Sẵn sàng phân tích.", text_color="#3B82F6")
            
            self.result_box.configure(state="normal")
            self.result_box.delete("0.0", "end")
            self.result_box.insert("0.0", "Đang chờ phân tích...")
            self.result_box.configure(state="disabled")

    def process_image(self):
        if not self.current_image_path:
            self.lbl_status.configure(text="Trạng thái: Vui lòng chọn ảnh trước!", text_color="#EF4444")
            return
            
        self.lbl_status.configure(text="Trạng thái: AI đang quét toàn bộ ảnh...", text_color="#F59E0B")
        self.update() 
        
        try:
            success, detections, status_msg = self.predictor.predict(self.current_image_path)
            
            if not success:
                self.lbl_status.configure(text=f"Trạng thái: {status_msg}", text_color="#EF4444")
                self.result_box.configure(state="normal")
                self.result_box.delete("0.0", "end")
                self.result_box.insert("0.0", "KHÔNG TÌM THẤY BỆNH\n\nAI không phát hiện ra đặc điểm bệnh lý nào đáng kể trong bức ảnh này.")
                self.result_box.configure(state="disabled")
                self.db.insert_history(self.current_image_path, "Không phát hiện", 0.0, "Hoàn tất")
                return

            self.lbl_status.configure(text=f"Trạng thái: {status_msg}", text_color="#10B981")
            
            # Khởi tạo công cụ vẽ đè lên ảnh hiển thị
            img_to_draw = self.display_image.copy()
            draw = ImageDraw.Draw(img_to_draw)
            
            # Lấy tỷ lệ resize để chỉnh lại tọa độ box
            orig_w, orig_h = self.original_pil_image.size
            disp_w, disp_h = self.display_image.size
            ratio_x = disp_w / orig_w
            ratio_y = disp_h / orig_h

            result_text = "KẾT QUẢ CHUẨN ĐOÁN CHI TIẾT:\n" + "="*35 + "\n\n"
            highest_conf = 0
            main_disease = ""

            for idx, det in enumerate(detections):
                x1, y1, x2, y2 = det["box"]
                conf = det["confidence"]
                color = det["color"]
                
                if conf > highest_conf:
                    highest_conf = conf
                    main_disease = det["vn_name"]

                # Chuyển đổi tọa độ box về hệ quy chiếu của ảnh đã resize
                nx1, ny1, nx2, ny2 = x1 * ratio_x, y1 * ratio_y, x2 * ratio_x, y2 * ratio_y
                
                # 1. Vẽ khung chữ nhật
                draw.rectangle([nx1, ny1, nx2, ny2], outline=color, width=3)
                
                # 2. VẼ THÊM NHÃN SỐ THỨ TỰ (Chống tràn viền trên)
                label_text = str(idx + 1)
                text_y = max(0, ny1 - 20) # Nếu ô vuông sát mép trên quá, đẩy nhãn xuống dưới
                
                # Vẽ cục nền màu cho con số để dễ đọc
                draw.rectangle([nx1, text_y, nx1 + 22, text_y + 20], fill=color)
                # Vẽ con số màu trắng lên trên cục nền
                draw.text((nx1 + 7, text_y + 3), label_text, fill="white")
                
                # 3. Ghi text vào bảng kết quả bên phải
                result_text += f"Vùng {idx + 1}: {det['vn_name'].upper()}\n"
                result_text += f"• Tỉ lệ chính xác: {conf:.1f}%\n"
                result_text += f"• Nguyên nhân & Giải thích: {det['cause']}\n"
                result_text += "-"*35 + "\n\n"

            # Cập nhật ảnh có vẽ khung lên giao diện
            self.tk_image = ImageTk.PhotoImage(img_to_draw)
            canvas_w, canvas_h = 600, 500
            x_center = (canvas_w - disp_w) // 2
            y_center = (canvas_h - disp_h) // 2
            self.canvas.delete("all")
            self.canvas.create_image(x_center, y_center, anchor="nw", image=self.tk_image)

            # Cập nhật text box
            self.result_box.configure(state="normal")
            self.result_box.delete("0.0", "end")
            self.result_box.insert("0.0", result_text)
            self.result_box.configure(state="disabled")

            # Lưu vào Database (chỉ lưu tên bệnh có độ tin cậy cao nhất đại diện cho ảnh)
            self.db.insert_history(self.current_image_path, main_disease, highest_conf, f"Phát hiện {len(detections)} vùng")

        except Exception as e:
            self.lbl_status.configure(text="Trạng thái: Lỗi xử lý!", text_color="#EF4444")
            self.result_box.configure(state="normal")
            self.result_box.delete("0.0", "end")
            self.result_box.insert("0.0", f"LỖI HỆ THỐNG:\n\n{str(e)}")
            self.result_box.configure(state="disabled")

    def show_history(self):
        history_window = ctk.CTkToplevel(self)
        history_window.title("Lịch sử phân tích")
        history_window.geometry("800x400")
        history_window.configure(fg_color="#F9FAFB")
        history_window.attributes("-topmost", True)

        textbox = ctk.CTkTextbox(history_window, width=780, height=380, font=("Consolas", 13), fg_color="#FFFFFF", text_color="#111827", border_width=1)
        textbox.pack(padx=10, pady=10)

        records = self.db.get_history(limit=20)
        
        if not records:
            textbox.insert("0.0", "Chưa có lịch sử nhận diện nào.")
        else:
            header = f"{'ID':<4} | {'Tên Ảnh':<25} | {'Bệnh Chính (Max Conf)':<22} | {'Tỉ lệ':<8} | {'Trạng thái'}\n"
            textbox.insert("end", header)
            textbox.insert("end", "="*95 + "\n")
            for r in records:
                name = r['image_name'] if len(r['image_name']) < 25 else r['image_name'][:22] + "..."
                disease = r['result'] if len(r['result']) < 22 else r['result'][:19] + "..."
                conf = f"{r['confidence']}%" if r['confidence'] else "N/A"
                status = r['detection_status']
                line = f"{r['id']:<4} | {name:<25} | {disease:<22} | {conf:<8} | {status}\n"
                textbox.insert("end", line)
        textbox.configure(state="disabled")

if __name__ == "__main__":
    app = PlantAIApp()
    app.mainloop()