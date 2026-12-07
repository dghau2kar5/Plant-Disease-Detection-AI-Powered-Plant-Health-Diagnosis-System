from ultralytics import YOLO
import os

class Predictor:
    def __init__(self):
        model_path = os.path.abspath('models/best.pt')
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Không tìm thấy file {model_path}.")
            
        print("Đang tải YOLOv8 Object Detection...")
        self.model = YOLO(model_path)
        
        # BỆNH TỔNG QUÁT
        self.knowledge_base = {
            # 1. NHÓM BỆNH ĐỐM VÒNG / CHÁY LÁ SỚM (Early Blight / Scab)
            "Apple Scab Leaf": {"vn_name": "Bệnh Vảy nến / Đốm lá", "cause": "Do nấm phát triển trong điều kiện ẩm ướt, tạo các vết đốm sần sùi sẫm màu. Cần loại bỏ lá bệnh và tăng độ thông thoáng.", "color": "#EF4444"},
            "Potato leaf early blight": {"vn_name": "Bệnh Đốm vòng (Cháy lá sớm)", "cause": "Do nấm Alternaria gây ra. Tạo các vết đốm đen có vòng tròn đồng tâm. Lây lan nhanh khi trời nóng ẩm.", "color": "#EF4444"},
            "Tomato Early blight leaf": {"vn_name": "Bệnh Đốm vòng (Cháy lá sớm)", "cause": "Do nấm Alternaria. Gây ra các đốm nâu đen, làm lá úa vàng và rụng sớm.", "color": "#EF4444"},
            
            # 2. NHÓM BỆNH SƯƠNG MAI / CHÁY LÁ MUỘN (Late Blight / Blight)
            "Corn leaf blight": {"vn_name": "Bệnh Cháy lá (Blight)", "cause": "Nấm/khuẩn tấn công làm lá khô héo thành các mảng lớn. Thường bùng phát khi độ ẩm không khí cao kéo dài.", "color": "#BE123C"},
            "Potato leaf late blight": {"vn_name": "Bệnh Sương mai (Cháy lá muộn)", "cause": "Do nấm Phytophthora. Vết bệnh thâm đen, lây lan cực kỳ nhanh, có thể làm thối rữa toàn bộ cây trong vài ngày.", "color": "#BE123C"},
            "Tomato leaf late blight": {"vn_name": "Bệnh Sương mai (Cháy lá muộn)", "cause": "Nấm Phytophthora tấn công. Xuất hiện các vết ướt sũng nước, sau chuyển thành thâm đen.", "color": "#BE123C"},

            # 3. NHÓM BỆNH RỈ SẮT (Rust)
            "Apple rust leaf": {"vn_name": "Bệnh Rỉ sắt", "cause": "Bào tử nấm bám vào lá, tạo ra các đốm nhô lên có màu cam, đỏ hoặc vàng gỉ sắt.", "color": "#F59E0B"},
            "Corn rust leaf": {"vn_name": "Bệnh Rỉ sắt", "cause": "Bào tử nấm bám vào lá, tạo ra các đốm nhô lên có màu cam, đỏ hoặc vàng gỉ sắt.", "color": "#F59E0B"},

            # 4. NHÓM BỆNH ĐỐM LÁ (Leaf Spot / Black Rot)
            "Bell_pepper leaf spot": {"vn_name": "Bệnh Đốm lá (Do Vi khuẩn)", "cause": "Khuẩn Xanthomonas lây qua nước bắn. Lá xuất hiện các đốm nâu nhỏ có quầng vàng xung quanh.", "color": "#EAB308"},
            "Tomato Septoria leaf spot": {"vn_name": "Bệnh Đốm lá Septoria", "cause": "Do nấm Septoria. Xuất hiện đốm tròn xám với viền đen. Gây rụng lá hàng loạt từ gốc lên ngọn.", "color": "#EAB308"},
            "Tomato leaf bacterial spot": {"vn_name": "Bệnh Đốm lá Vi khuẩn", "cause": "Các đốm đen nhỏ li ti, mép lá bị cháy sém. Thường lây lan qua dụng cụ cắt tỉa hoặc côn trùng.", "color": "#EAB308"},
            "Corn Gray leaf spot": {"vn_name": "Bệnh Đốm xám", "cause": "Tạo các vệt dọc theo gân lá màu xám, làm giảm khả năng quang hợp nghiêm trọng.", "color": "#9CA3AF"},
            "grape leaf black rot": {"vn_name": "Bệnh Thối đen / Đốm mắt cua", "cause": "Do nấm Guignardia gây ra. Các đốm nâu nhỏ lớn dần và lõm xuống.", "color": "#6B7280"},

            # 5. NHÓM BỆNH VIRUS (Khảm lá / Xoăn ngọn)
            "Tomato leaf mosaic virus": {"vn_name": "Bệnh Khảm lá (Virus)", "cause": "Lá lốm đốm mảng xanh mảng vàng, biến dạng. KHÔNG CÓ THUỐC CHỮA. Phải nhổ bỏ cây để tránh rầy/rệp lây sang cây khác.", "color": "#8B5CF6"},
            "Tomato leaf yellow virus": {"vn_name": "Bệnh Vàng lá Xoăn ngọn (Virus)", "cause": "Bọ phấn trắng truyền virus. Lá vàng úa, ngọn quéo lại, cây ngừng phát triển. Cần nhổ bỏ và diệt côn trùng.", "color": "#8B5CF6"},

            # 6. NHÓM BỆNH NẤM TRẮNG / NẤM MỐC
            "Squash Powdery mildew leaf": {"vn_name": "Bệnh Phấn trắng", "cause": "Bề mặt lá bị phủ một lớp bột nấm màu trắng hoặc xám do độ ẩm cao mà thiếu lưu thông không khí.", "color": "#D1D5DB"},
            "Tomato mold leaf": {"vn_name": "Bệnh Nấm mốc lá", "cause": "Xuất hiện mảng mốc màu ô liu hoặc vàng xám ở mặt dưới lá. Xảy ra khi trồng trong nhà màng quá kín.", "color": "#A16207"},

            # 7. SÂU HẠI / CÔN TRÙNG
            "Tomato two spotted spider mites leaf": {"vn_name": "Nhện đỏ phá hoại", "cause": "Nhện đỏ chích hút mặt dưới lá, làm lá xuất hiện các chấm trắng li ti, sau đó vàng và rụng. Cần xịt nước mạnh hoặc dùng dầu neem.", "color": "#B91C1C"},

            # 8. CLASS LỖI DATA 
            "12": {"vn_name": "Phát hiện bất thường", "cause": "AI khoanh vùng một đặc điểm bất thường nhưng chưa thể phân loại chính xác.", "color": "#3B82F6"},

            # 9. 4 LỚP BỆNH VẾT NHỎ
            "LEAF CURL": {"vn_name": "Bệnh Xoăn lá", "cause": "Do virus truyền qua rệp hoặc bọ phấn chích hút. Lá quăn queo, mép cuốn vào trong. Cần loại bỏ lá bệnh và phun trừ côn trùng chích hút.", "color": "#8B5CF6"},
            "LEAF SPOT": {"vn_name": "Bệnh Đốm lá", "cause": "Do nấm hoặc vi khuẩn phát triển trong điều kiện ẩm ướt. Xuất hiện đốm nâu đen. Cần tỉa thông thoáng và phun thuốc gốc đồng.", "color": "#EAB308"},
            "POWDERY MILDEW": {"vn_name": "Bệnh Phấn trắng", "cause": "Lớp bột nấm màu trắng phủ trên mặt lá làm giảm quang hợp. Đặt cây nơi đủ ánh sáng và phun thuốc trị nấm phấn trắng.", "color": "#D1D5DB"},
            "SMALL HOLE": {"vn_name": "Lá bị thủng/rỗ", "cause": "Do sâu bọ gặm nhấm hoặc vết bệnh hoại tử lâu ngày rụng tạo lỗ. Cần kiểm tra mặt dưới lá và dùng thuốc trừ sâu sinh học.", "color": "#F97316"},

            # 10. CLASS BỆNH HÉO 
            "Bacterial-Wilt": {"vn_name": "Bệnh Héo rũ do Vi khuẩn", "cause": "Vi khuẩn tấn công làm mạch dẫn tắc nghẽn, cây héo rũ gập xuống rất nhanh dù lá vẫn còn xanh. Bệnh này lây cực kỳ nhanh, cần nhổ bỏ tiêu hủy và rắc vôi xử lý đất.", "color": "#D97706"}
        }

        # NHÓM CÂY KHỎE MẠNH 
        self.healthy_classes = [
            "Apple leaf", "Bell_pepper leaf", "Blueberry leaf", "Cherry leaf", 
            "Peach leaf", "Potato leaf", "Raspberry leaf", "Soyabean leaf", 
            "Soybean leaf", "Strawberry leaf", "Tomato leaf", "grape leaf"
        ]

    def predict(self, image_path, conf_threshold=0.3):
        results = self.model.predict(image_path, conf=conf_threshold, verbose=False)
        result = results[0]
        
        detections = []
        
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0]) * 100
            name = self.model.names[cls_id]
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            # Xử lý: Nếu nằm trong nhóm lá khỏe
            if name in self.healthy_classes or 'healthy' in name.lower():
                info = {"vn_name": "Lá Khỏe Mạnh", "cause": "Không phát hiện nấm, khuẩn hay virus. Cây đang phát triển tốt.", "color": "#10B981"}
            # Xử lý: Lấy từ từ điển
            elif name in self.knowledge_base:
                info = self.knowledge_base[name]
            # Xử lý: Dự phòng nếu có tên mới phát sinh
            else:
                info = {"vn_name": "Vết Bệnh Chưa Xác Định", "cause": "Có dấu hiệu tổn thương trên lá.", "color": "#EF4444"}
                
            detections.append({
                "class_name": name,
                "vn_name": info["vn_name"],
                "cause": info["cause"],
                "color": info["color"],
                "confidence": conf,
                "box": (x1, y1, x2, y2)
            })
            
        if len(detections) == 0:
            return False, [], "Không tìm thấy lá cây hoặc vết bệnh nào rõ ràng trong ảnh."
            
        return True, detections, f"Đã quét xong: Phát hiện {len(detections)} vùng đáng chú ý."