import os
import shutil
import random

def setup_directories(base_dir):
    # Tạo cấu trúc train, validation, test
    for split in ['train', 'validation', 'test']:
        for category in ['healthy', 'unhealthy']:
            os.makedirs(os.path.join(base_dir, split, category), exist_ok=True)

def process_and_split_data(raw_dir, out_dir, split_ratio=(0.7, 0.2, 0.1)):
    """
    Tỷ lệ chia: 70% Train, 20% Validation, 10% Test.
    """
    setup_directories(out_dir)
    
    # CHỈ ĐỊNH RÕ: Chỉ lấy ảnh từ thư mục 'color' bên trong 'raw_data'
    target_dir = os.path.join(raw_dir, 'color')
    
    if not os.path.exists(target_dir):
        print(f"Lỗi: Không tìm thấy thư mục '{target_dir}'.")
        print("Hãy đảm bảo bạn đã copy thư mục 'color' vào bên trong thư mục 'raw_data'.")
        return

    for folder in os.listdir(target_dir):
        folder_path = os.path.join(target_dir, folder)
        if not os.path.isdir(folder_path):
            continue
            
        # Quy đổi về 2 class: Nếu tên thư mục chứa chữ 'healthy' -> class healthy, ngược lại -> unhealthy
        category = 'healthy' if 'healthy' in folder.lower() else 'unhealthy'
        
        # Lấy danh sách file ảnh hợp lệ
        images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        random.shuffle(images) # Xáo trộn ngẫu nhiên
        
        total = len(images)
        if total == 0:
            continue

        # Tính toán mốc cắt
        train_idx = int(total * split_ratio[0])
        val_idx = train_idx + int(total * split_ratio[1])
        
        train_imgs = images[:train_idx]
        val_imgs = images[train_idx:val_idx]
        test_imgs = images[val_idx:]
        
        def copy_files(file_list, split_name):
            for img in file_list:
                src_path = os.path.join(folder_path, img)
                # Gắn thêm tên thư mục gốc vào tên file để tránh trùng lặp tên giữa các loài cây
                dst_name = f"{folder}_{img}"
                dst_path = os.path.join(out_dir, split_name, category, dst_name)
                shutil.copy2(src_path, dst_path)
                
        # Thực hiện copy
        copy_files(train_imgs, 'train')
        copy_files(val_imgs, 'validation')
        copy_files(test_imgs, 'test')
        
        print(f"Đã xử lý: {folder} -> Phân loại vào: {category} ({total} ảnh)")

if __name__ == "__main__":
    print("Bắt đầu xử lý và chia dataset...")
    process_and_split_data('raw_data', 'dataset')
    print("Hoàn tất! Cấu trúc dữ liệu đã sẵn sàng trong thư mục 'dataset/'.")