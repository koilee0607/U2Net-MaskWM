import os
from PIL import Image
import torch
from torch.utils.data import Dataset
from torchvision.transforms import Compose, ToTensor, Normalize


class MaskDataset(Dataset):
    def __init__(self, data_root, stage='stage1', subfolder=None):
        self.data_root = data_root
        self.stage = stage
        self.subfolder = subfolder  # 新增：指定子文件夹
        self._update_stage_config()
        
        # 获取所有图片文件的相对路径列表（支持子文件夹）
        original_dir = os.path.join(data_root, 'original')
        if not os.path.exists(original_dir):
            raise ValueError(f"Original directory not found: {original_dir}")
        
        # 如果指定了subfolder，只扫描该子文件夹
        if subfolder:
            scan_dir = os.path.join(original_dir, subfolder)
            if not os.path.exists(scan_dir):
                raise ValueError(f"Subfolder not found: {scan_dir}")
            # 扫描指定子文件夹，但返回的路径包含subfolder前缀
            self.image_names = self._scan_images(scan_dir, prefix=subfolder)
            print(f"MaskDataset: Using subfolder '{subfolder}'")
        else:
            # 扫描所有子文件夹
            self.image_names = self._scan_images(original_dir, prefix='')
            print(f"MaskDataset: Using all subfolders")
        
        if len(self.image_names) == 0:
            scan_location = f"{original_dir}/{subfolder}" if subfolder else original_dir
            raise ValueError(f"No images found in {scan_location}")
        
        # 图像变换
        self.transform = Compose([
            ToTensor(),
            Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
        ])
        
        print(f"MaskDataset initialized with {len(self.image_names)} images, stage: {stage}")
    
    def _scan_images(self, root_dir, prefix=''):
        """递归扫描目录，返回所有图片的相对路径列表
        
        支持两种目录结构：
        1. 扁平结构：original/img1.png
        2. 子文件夹结构：original/qf50/img1.png, original/qf75/img1.png
        
        Args:
            root_dir: 要扫描的根目录
            prefix: 路径前缀（如 'qf75'），用于保持完整相对路径
        
        返回的路径示例：
        - 'img1.png' (扁平结构)
        - 'qf75/img1.png' (子文件夹结构，包含prefix)
        """
        image_extensions = ('.png', '.jpg', '.jpeg', '.bmp')
        image_paths = []
        
        for root, dirs, files in os.walk(root_dir):
            for filename in files:
                if filename.lower().endswith(image_extensions):
                    # 计算相对于root_dir的路径
                    full_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(full_path, root_dir)
                    
                    # 如果有prefix，添加到路径前面
                    if prefix:
                        final_path = os.path.join(prefix, rel_path)
                    else:
                        final_path = rel_path
                    
                    image_paths.append(final_path)
        
        return sorted(image_paths)  # 排序以保证一致性
    
    def _update_stage_config(self):
        """根据stage设置processed_dir"""
        if self.stage == 'stage1':
            self.processed_dir = 'original'
        elif self.stage == 'stage2':
            self.processed_dir = 'embedded'
        else:  # stage3
            self.processed_dir = 'distorted'
    
    def set_stage(self, stage):
        """动态切换训练阶段"""
        self.stage = stage
        self._update_stage_config()
        print(f"Dataset stage switched to: {stage}")
    
    def __len__(self):
        return len(self.image_names)
    
    def __getitem__(self, idx):
        # img_name现在是相对路径，可能包含子文件夹，如 'qf50/img1.jpg'
        img_rel_path = self.image_names[idx]
        
        # 构建original和processed的完整路径（支持子文件夹）
        original_path = os.path.join(self.data_root, 'original', img_rel_path)
        processed_path = os.path.join(self.data_root, self.processed_dir, img_rel_path)
        
        # 构建mask路径：将扩展名改为.png（因为masks是png格式）
        # 例如：'QF75/img.jpg' -> 'QF75/img.png'
        img_base = os.path.splitext(img_rel_path)[0]  # 去掉扩展名
        mask_rel_path = img_base + '.png'  # 添加.png扩展名
        mask_path = os.path.join(self.data_root, 'masks', mask_rel_path)
        
        # 检查文件是否存在
        for path in [original_path, processed_path, mask_path]:
            if not os.path.exists(path):
                raise FileNotFoundError(f"File not found: {path}")
        
        # 加载图像
        original = Image.open(original_path).convert('RGB')
        processed = Image.open(processed_path).convert('RGB')
        mask = Image.open(mask_path).convert('L')  # 灰度图
        
        # 转换为tensor
        original = self.transform(original)
        processed = self.transform(processed)
        mask = ToTensor()(mask)  # mask不需要normalize
        
        # Fuse操作：fused = processed * mask + original * (1 - mask)
        fused = processed * mask + original * (1 - mask)
        
        return fused, mask
