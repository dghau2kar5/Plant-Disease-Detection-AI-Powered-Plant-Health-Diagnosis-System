import os
import json
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
from tensorflow.keras.preprocessing import image_dataset_from_directory

# Cấu hình
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
BASE_DIR = 'dataset'
MODEL_DIR = 'models'

def plot_training_history():
    """Vẽ biểu đồ quá trình học từ file lịch sử"""
    hist_path = os.path.join(MODEL_DIR, 'training_history.json')
    if not os.path.exists(hist_path):
        print("Không tìm thấy file lịch sử huấn luyện.")
        return

    with open(hist_path, 'r') as f:
        history = json.load(f)

    epochs = range(1, len(history['accuracy']) + 1)

    plt.figure(figsize=(12, 5))
    
    # Biểu đồ Accuracy
    plt.subplot(1, 2, 1)
    plt.plot(epochs, history['accuracy'], 'b-', label='Train Accuracy')
    plt.plot(epochs, history['val_accuracy'], 'r-', label='Validation Accuracy')
    plt.title('Độ chính xác (Accuracy)')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.legend()

    # Biểu đồ Loss
    plt.subplot(1, 2, 2)
    plt.plot(epochs, history['loss'], 'b-', label='Train Loss')
    plt.plot(epochs, history['val_loss'], 'r-', label='Validation Loss')
    plt.title('Độ mất mát (Loss)')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()

    plt.tight_layout()
    chart_path = os.path.join(MODEL_DIR, 'training_chart.png')
    plt.savefig(chart_path)
    print(f"Đã lưu biểu đồ huấn luyện tại: {chart_path}")

def evaluate_model():
    """Đánh giá mô hình trên tập Test"""
    model_path = os.path.join(MODEL_DIR, 'plant_model.keras')
    if not os.path.exists(model_path):
        print("Không tìm thấy model. Hãy chắc chắn bạn đã chạy file train.py thành công.")
        return

    print("Đang tải tập dữ liệu Test...")
    # Chú ý: shuffle=False để nhãn (labels) không bị xáo trộn khi so sánh
    test_dataset = image_dataset_from_directory(
        os.path.join(BASE_DIR, 'test'),
        shuffle=False,
        batch_size=BATCH_SIZE,
        image_size=IMG_SIZE
    )

    class_names = test_dataset.class_names

    print("Đang tải model và dự đoán...")
    model = tf.keras.models.load_model(model_path)
    
    # Lấy nhãn thực tế
    y_true = np.concatenate([y for x, y in test_dataset], axis=0)
    
    # Dự đoán
    predictions = model.predict(test_dataset)
    y_pred = np.argmax(predictions, axis=1)

    # 1. In Classification Report (Accuracy, Precision, Recall, F1)
    print("\n" + "="*50)
    print("BÁO CÁO PHÂN LOẠI (CLASSIFICATION REPORT)")
    print("="*50)
    print(classification_report(y_true, y_pred, target_names=class_names))

    # 2. Vẽ Confusion Matrix
    cm = confusion_matrix(y_true, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=class_names)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    disp.plot(cmap=plt.cm.Blues, ax=ax)
    plt.title('Ma trận nhầm lẫn (Confusion Matrix)')
    
    cm_path = os.path.join(MODEL_DIR, 'confusion_matrix.png')
    plt.savefig(cm_path)
    print(f"\nĐã lưu ảnh Confusion Matrix tại: {cm_path}")

if __name__ == '__main__':
    plot_training_history()
    evaluate_model()