#!/usr/bin/env python3
"""
数据集测试脚本 - 在训练前验证配置
"""
import os
import sys
from omegaconf import OmegaConf
from utils.mask_loader import MaskDataset

def test_dataset():
    print("="*60)
    print("数据集配置测试")
    print("="*60)
    
    # 加载配置
    config_path = "configs/train/train_u2net.yaml"
    if not os.path.exists(config_path):
        print(f"❌ 配置文件不存在: {config_path}")
        return False
    
    config = OmegaConf.load(config_path)
    print(f"✅ 配置文件加载成功")
    
    # 显示关键配置
    print(f"\n📋 关键配置:")
    print(f"  dataset_path: {config.dataset_path}")
    print(f"  subfolder: {config.get('subfolder', 'None')}")
    print(f"  stage1_steps: {config.get('stage1_steps', 500)}")
    print(f"  stage2_steps: {config.get('stage2_steps', 1000)}")
    print(f"  num_training_steps: {config.num_training_steps}")
    
    # 检查目录是否存在
    print(f"\n📁 目录检查:")
    dataset_path = config.dataset_path
    subfolder = config.get('subfolder', None)
    
    if subfolder:
        subfolder = subfolder.strip()
        if not subfolder:
            subfolder = None
    
    # 检查original目录
    original_dir = os.path.join(dataset_path, 'original')
    if not os.path.exists(original_dir):
        print(f"❌ Original目录不存在: {original_dir}")
        return False
    print(f"✅ Original目录存在: {original_dir}")
    
    # 检查subfolder
    if subfolder:
        subfolder_path = os.path.join(original_dir, subfolder)
        if not os.path.exists(subfolder_path):
            print(f"❌ 子文件夹不存在: {subfolder_path}")
            print(f"   请检查大小写是否正确！")
            print(f"   当前子文件夹列表:")
            try:
                subdirs = [d for d in os.listdir(original_dir) if os.path.isdir(os.path.join(original_dir, d))]
                for d in subdirs:
                    print(f"     - {d}")
            except:
                pass
            return False
        print(f"✅ 子文件夹存在: {subfolder_path}")
    
    # 检查masks目录
    masks_dir = os.path.join(dataset_path, 'masks')
    if not os.path.exists(masks_dir):
        print(f"❌ Masks目录不存在: {masks_dir}")
        return False
    print(f"✅ Masks目录存在: {masks_dir}")
    
    if subfolder:
        masks_subfolder = os.path.join(masks_dir, subfolder)
        if not os.path.exists(masks_subfolder):
            print(f"❌ Masks子文件夹不存在: {masks_subfolder}")
            return False
        print(f"✅ Masks子文件夹存在: {masks_subfolder}")
    
    # 尝试创建数据集
    print(f"\n🔧 创建数据集测试:")
    try:
        dataset = MaskDataset(
            data_root=config.dataset_path,
            stage='stage1',
            subfolder=subfolder
        )
        print(f"✅ 数据集创建成功!")
        print(f"   图片数量: {len(dataset)}")
        
        # 测试加载第一张图片
        if len(dataset) > 0:
            print(f"\n🖼️  加载第一张图片测试:")
            try:
                fused, mask = dataset[0]
                print(f"✅ 图片加载成功!")
                print(f"   Fused shape: {fused.shape}")
                print(f"   Mask shape: {mask.shape}")
                print(f"   第一张图片路径: {dataset.image_names[0]}")
            except Exception as e:
                print(f"❌ 图片加载失败: {e}")
                return False
        
        # 显示前5张图片的路径
        print(f"\n📋 前5张图片路径:")
        for i, img_path in enumerate(dataset.image_names[:5]):
            print(f"  {i+1}. {img_path}")
        
        if len(dataset) > 5:
            print(f"  ... (共 {len(dataset)} 张)")
        
    except Exception as e:
        print(f"❌ 数据集创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 检查stage配置
    print(f"\n⚙️  训练阶段配置:")
    stage1_end = config.get('stage1_steps', 500)
    stage2_end = config.get('stage2_steps', 1000)
    total_steps = config.num_training_steps
    
    if stage1_end >= total_steps:
        print(f"✅ 单阶段训练模式（只使用original）")
        print(f"   Stage 1: 步数 1-{total_steps}")
    else:
        print(f"⚠️  多阶段训练模式")
        print(f"   Stage 1: 步数 1-{stage1_end}")
        print(f"   Stage 2: 步数 {stage1_end+1}-{stage2_end}")
        print(f"   Stage 3: 步数 {stage2_end+1}-{total_steps}")
        print(f"   警告：确保存在 embedded/ 和 distorted/ 目录！")
    
    print(f"\n" + "="*60)
    print(f"✅ 所有检查通过！可以开始训练。")
    print(f"="*60)
    
    return True

if __name__ == "__main__":
    success = test_dataset()
    sys.exit(0 if success else 1)

