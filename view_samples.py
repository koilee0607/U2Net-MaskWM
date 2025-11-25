#!/usr/bin/env python3
"""
样本可视化查看脚本 - 快速对比查看验证样本
"""
import argparse
from PIL import Image
import matplotlib.pyplot as plt
from pathlib import Path
import sys


def view_single_sample(sample_dir, save_path=None):
    """查看单个样本的4张图片对比"""
    sample_dir = Path(sample_dir)
    
    if not sample_dir.exists():
        print(f"❌ 目录不存在: {sample_dir}")
        return
    
    fig, axes = plt.subplots(1, 4, figsize=(20, 5))
    
    images = [
        ('fused.png', 'Input (Fused)', None),
        ('mask_gt.png', 'Ground Truth', 'gray'),
        ('mask_pred.png', 'Prediction (Raw)', 'gray'),
        ('mask_pred_binary.png', 'Prediction (Binary)', 'gray')
    ]
    
    for idx, (filename, title, cmap) in enumerate(images):
        img_path = sample_dir / filename
        if img_path.exists():
            img = Image.open(img_path)
            axes[idx].imshow(img, cmap=cmap)
            axes[idx].set_title(title, fontsize=14, fontweight='bold')
            axes[idx].axis('off')
        else:
            axes[idx].text(0.5, 0.5, 'Not Found', ha='center', va='center')
            axes[idx].set_title(title, fontsize=14)
            axes[idx].axis('off')
    
    plt.suptitle(f'Sample: {sample_dir.name}', fontsize=16, fontweight='bold')
    plt.tight_layout()
    
    if save_path:
        # 智能路径：如果是相对路径（仅文件名），保存到验证目录
        save_path = Path(save_path)
        if not save_path.is_absolute() and len(save_path.parts) == 1:
            # 保存到sample_dir的父目录（validation目录）
            validation_dir = sample_dir.parent
            save_path = validation_dir / save_path.name
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✅ 保存到: {save_path}")
    else:
        plt.show()


def view_grid(validation_dir, num_samples=5, save_path=None):
    """网格查看多个样本"""
    validation_dir = Path(validation_dir)
    
    if not validation_dir.exists():
        print(f"❌ 目录不存在: {validation_dir}")
        return
    
    # 找到所有样本目录
    sample_dirs = sorted(validation_dir.glob('sample_*'))[:num_samples]
    
    if not sample_dirs:
        print(f"❌ 未找到样本目录: {validation_dir}/sample_*")
        return
    
    actual_num = len(sample_dirs)
    print(f"📊 显示 {actual_num} 个样本")
    
    fig, axes = plt.subplots(actual_num, 4, figsize=(20, 5*actual_num))
    
    # 确保axes是2D数组
    if actual_num == 1:
        axes = axes.reshape(1, -1)
    
    image_types = ['fused.png', 'mask_gt.png', 'mask_pred.png', 'mask_pred_binary.png']
    titles = ['Input', 'Ground Truth', 'Prediction (Raw)', 'Prediction (Binary)']
    cmaps = [None, 'gray', 'gray', 'gray']
    
    for row, sample_dir in enumerate(sample_dirs):
        for col, (img_type, title, cmap) in enumerate(zip(image_types, titles, cmaps)):
            img_path = sample_dir / img_type
            if img_path.exists():
                img = Image.open(img_path)
                axes[row, col].imshow(img, cmap=cmap)
            else:
                axes[row, col].text(0.5, 0.5, 'Not Found', ha='center', va='center')
            
            axes[row, col].axis('off')
            
            # 只在第一行显示列标题
            if row == 0:
                axes[row, col].set_title(title, fontsize=14, fontweight='bold')
        
        # 在左侧显示样本编号
        axes[row, 0].text(-0.1, 0.5, f'{sample_dir.name}', 
                         transform=axes[row, 0].transAxes,
                         fontsize=12, fontweight='bold',
                         ha='right', va='center')
    
    plt.suptitle(f'Validation: {validation_dir.name}', fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    if save_path:
        # 智能路径：如果是相对路径（仅文件名），保存到验证目录
        save_path = Path(save_path)
        if not save_path.is_absolute() and len(save_path.parts) == 1:
            # 保存到validation_dir
            save_path = validation_dir / save_path.name
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✅ 保存到: {save_path}")
    else:
        plt.show()


def view_comparison(validation_dirs, sample_idx=1, save_path=None):
    """对比不同验证结果的同一个样本"""
    num_models = len(validation_dirs)
    
    fig, axes = plt.subplots(num_models, 4, figsize=(20, 5*num_models))
    
    # 确保axes是2D数组
    if num_models == 1:
        axes = axes.reshape(1, -1)
    
    image_types = ['fused.png', 'mask_gt.png', 'mask_pred.png', 'mask_pred_binary.png']
    titles = ['Input', 'Ground Truth', 'Prediction (Raw)', 'Prediction (Binary)']
    cmaps = [None, 'gray', 'gray', 'gray']
    
    first_val_dir = None
    for row, val_dir in enumerate(validation_dirs):
        val_path = Path(val_dir)
        if row == 0:
            first_val_dir = val_path  # 保存第一个验证目录用于智能保存
        sample_dir = val_path / f'sample_{sample_idx}'
        
        model_name = val_path.name
        
        for col, (img_type, title, cmap) in enumerate(zip(image_types, titles, cmaps)):
            img_path = sample_dir / img_type
            if img_path.exists():
                img = Image.open(img_path)
                axes[row, col].imshow(img, cmap=cmap)
            else:
                axes[row, col].text(0.5, 0.5, 'Not Found', ha='center', va='center')
            
            axes[row, col].axis('off')
            
            # 只在第一行显示列标题
            if row == 0:
                axes[row, col].set_title(title, fontsize=14, fontweight='bold')
        
        # 在左侧显示模型名称
        axes[row, 0].text(-0.1, 0.5, model_name, 
                         transform=axes[row, 0].transAxes,
                         fontsize=10, fontweight='bold',
                         ha='right', va='center',
                         rotation=0, wrap=True)
    
    plt.suptitle(f'Model Comparison - Sample {sample_idx}', fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    if save_path:
        # 智能路径：如果是相对路径（仅文件名），保存到第一个验证目录
        save_path = Path(save_path)
        if not save_path.is_absolute() and len(save_path.parts) == 1 and first_val_dir:
            # 保存到第一个validation目录
            save_path = first_val_dir / save_path.name
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✅ 保存到: {save_path}")
    else:
        plt.show()


def list_samples(validation_dir):
    """列出所有可用的样本"""
    validation_dir = Path(validation_dir)
    
    if not validation_dir.exists():
        print(f"❌ 目录不存在: {validation_dir}")
        return
    
    sample_dirs = sorted(validation_dir.glob('sample_*'))
    
    if not sample_dirs:
        print(f"❌ 未找到样本: {validation_dir}/sample_*")
        return
    
    print(f"📁 验证目录: {validation_dir}")
    print(f"📊 找到 {len(sample_dirs)} 个样本:\n")
    
    for sample_dir in sample_dirs:
        files = list(sample_dir.glob('*.png'))
        print(f"  {sample_dir.name}: {len(files)} 张图片")
        for f in sorted(files):
            size = f.stat().st_size / 1024  # KB
            print(f"    - {f.name} ({size:.1f} KB)")
    
    print(f"\n💡 总磁盘空间: {sum(f.stat().st_size for d in sample_dirs for f in d.glob('*.png')) / 1024 / 1024:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description='验证样本可视化查看工具')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 子命令1: 查看单个样本
    parser_single = subparsers.add_parser('single', help='查看单个样本')
    parser_single.add_argument('sample_dir', help='样本目录路径 (如: results/validation_xxx/sample_1)')
    parser_single.add_argument('-o', '--output', help='保存图片路径（仅文件名则自动保存到验证目录）')
    
    # 子命令2: 网格查看多个样本
    parser_grid = subparsers.add_parser('grid', help='网格查看多个样本')
    parser_grid.add_argument('validation_dir', help='验证结果目录 (如: results/validation_xxx)')
    parser_grid.add_argument('-n', '--num', type=int, default=5, help='显示多少个样本（默认5）')
    parser_grid.add_argument('-o', '--output', help='保存图片路径（仅文件名则自动保存到验证目录）')
    
    # 子命令3: 对比不同模型
    parser_compare = subparsers.add_parser('compare', help='对比不同模型的同一样本')
    parser_compare.add_argument('validation_dirs', nargs='+', help='多个验证结果目录')
    parser_compare.add_argument('-s', '--sample', type=int, default=1, help='样本编号（默认1）')
    parser_compare.add_argument('-o', '--output', help='保存图片路径（仅文件名则自动保存到第一个验证目录）')
    
    # 子命令4: 列出样本
    parser_list = subparsers.add_parser('list', help='列出所有样本')
    parser_list.add_argument('validation_dir', help='验证结果目录')
    
    args = parser.parse_args()
    
    if args.command == 'single':
        view_single_sample(args.sample_dir, args.output)
    elif args.command == 'grid':
        view_grid(args.validation_dir, args.num, args.output)
    elif args.command == 'compare':
        view_comparison(args.validation_dirs, args.sample, args.output)
    elif args.command == 'list':
        list_samples(args.validation_dir)
    else:
        parser.print_help()
        print("\n💡 示例:")
        print("  # 查看单个样本")
        print("  python view_samples.py single results/validation_xxx/sample_1")
        print()
        print("  # 网格查看前5个样本，保存到验证目录")
        print("  python view_samples.py grid results/validation_xxx -n 5 -o samples_grid.png")
        print("  # → 自动保存到: results/validation_xxx/samples_grid.png")
        print()
        print("  # 对比不同模型")
        print("  python view_samples.py compare results/validation_best_acc_* results/validation_best_loss_*")
        print()
        print("  # 对比并保存（保存到第一个验证目录）")
        print("  python view_samples.py compare results/validation_* -o model_comparison.png")
        print()
        print("  # 列出所有样本")
        print("  python view_samples.py list results/validation_xxx")


if __name__ == '__main__':
    main()

