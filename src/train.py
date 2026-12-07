from ultralytics import YOLO
import os

def train_yolo_model():
    print("Đang khởi tạo mô hình YOLOv8 Nano...")
    model = YOLO('yolov8n.pt') 

    print("Bắt đầu huấn luyện (Training)...")
    dataset_yaml_path = os.path.abspath("yolo_dataset/data.yaml")
    
    # Bắt đầu quá trình học
    results = model.train(
        data=dataset_yaml_path,
        epochs=30,      # Số vòng lặp
        imgsz=800,      # Kích thước ảnh tiêu chuẩn của YOLO
        batch=8,       # Số lượng ảnh đưa vào RAM mỗi lần
        plots=True,     # Tự động vẽ biểu đồ đánh giá
        name='plant_disease_model_v2'
    )
    
    print("\nHuấn luyện hoàn tất!")
    print("Mô hình tốt nhất (best.pt) và các biểu đồ đánh giá đã được lưu trong thư mục: runs/detect/plant_disease_model/weights/")

if __name__ == '__main__':
    train_yolo_model()