#!/usr/bin/env python3
"""
U2-Net批量验证脚本 - 在验证集上评估模型性能
"""
import os
import torch
import argparse
from PIL import Image
from tqdm import tqdm
import numpy as np
from torchvision.transforms import Compose, ToTensor, Normalize
from models.U2Net_Model import U2NETP
from datetime import datetime


def calculate_metrics(pred, target):
    """计算评估指标"""
    # 二值化
    pred_binary = pred.gt(0.5).float()
    target_binary = target.gt(0.5).float()
    
    # Accuracy: 像素级准确率
    accuracy = (pred_binary == target_binary).float().mean().item()
    
    # IoU: 交并比
    intersection = (pred_binary * target_binary).sum()
    union = pred_binary.sum() + target_binary.sum() - intersection
    iou = (intersection / (union + 1e-8)).item()
    
    # Precision: 预测为正的样本中有多少是真正例
    pred_positive = pred_binary.sum()
    true_positive = (pred_binary * target_binary).sum()
    precision = (true_positive / (pred_positive + 1e-8)).item()
    
    # Recall: 真正例中有多少被预测出来
    target_positive = target_binary.sum()
    recall = (true_positive / (target_positive + 1e-8)).item()
    
    # F1 Score
    f1 = 2 * precision * recall / (precision + recall + 1e-8)
    
    return {
        'accuracy': accuracy,
        'iou': iou,
        'precision': precision,
        'recall': recall,
        'f1': f1
    }


def scan_images(root_dir):
    """递归扫描所有图片"""
    image_paths = []
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                rel_path = os.path.relpath(os.path.join(root, file), root_dir)
                image_paths.append(rel_path)
    return sorted(image_paths)


def main(args):
    # 生成输出目录（根据用户配置添加时间戳和模型名称）
    if args.no_timestamp:
        output_dir = args.output_dir
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 提取模型名称作为标识（可选）
        if args.model_name:
            model_id = args.model_name
        else:
            # 从模型路径自动提取模型名称
            model_filename = os.path.basename(args.model_path)
            model_id = os.path.splitext(model_filename)[0]  # 去掉.pth扩展名
        
        # 构建输出目录
        if args.output_dir == 'results/validation':  # 如果是默认目录
            output_dir = f'results/validation_{model_id}_{timestamp}'
        else:
            # 如果用户指定了目录，在目录名后加时间戳和模型名
            output_dir = f'{args.output_dir}_{model_id}_{timestamp}'
    
    print("=" * 60)
    print("U2-Net 模型验证")
    print("=" * 60)
    print(f"模型路径: {args.model_path}")
    print(f"验证数据: {args.data_root}")
    print(f"子文件夹: {args.subfolder if args.subfolder else '所有'}")
    print(f"处理类型: {args.processed_type}")
    print(f"设备: {args.device}")
    print(f"输出目录: {output_dir}")
    print("=" * 60)
    print()
    
    device = torch.device(args.device)
    
    # 加载模型
    print("正在加载模型...")
    model = U2NETP(in_ch=3, out_ch=1).to(device)
    model.load_state_dict(torch.load(args.model_path, map_location=device))
    model.eval()
    print("✅ 模型加载成功")
    print()
    
    # 图像变换
    transform = Compose([
        ToTensor(),
        Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
    ])
    
    # 扫描图片
    print("正在扫描验证图片...")
    if args.subfolder:
        scan_dir = os.path.join(args.data_root, 'original', args.subfolder)
    else:
        scan_dir = os.path.join(args.data_root, 'original')
    
    image_names = scan_images(scan_dir)
    
    if args.subfolder:
        # 如果指定了子文件夹，需要加上前缀
        image_names = [os.path.join(args.subfolder, name) for name in image_names]
    
    print(f"✅ 找到 {len(image_names)} 张图片")
    print()
    
    if args.max_samples and args.max_samples < len(image_names):
        print(f"⚠️  仅验证前 {args.max_samples} 张图片（快速测试）")
        image_names = image_names[:args.max_samples]
        print()
    
    # 验证
    all_metrics = []
    failed_images = []
    
    print("开始验证...")
    with torch.no_grad():
        for idx, img_rel_path in enumerate(tqdm(image_names, desc="Validating")):
            try:
                # 构建路径
                # original和processed使用原始扩展名（.jpg）
                original_path = os.path.join(args.data_root, 'original', img_rel_path)
                processed_path = os.path.join(args.data_root, args.processed_type, img_rel_path)
                
                # mask使用.png扩展名
                img_base = os.path.splitext(img_rel_path)[0]
                mask_rel_path = img_base + '.png'
                mask_path = os.path.join(args.data_root, 'masks', mask_rel_path)
                
                # 检查文件是否存在
                if not all([os.path.exists(p) for p in [original_path, processed_path, mask_path]]):
                    failed_images.append((img_rel_path, "文件缺失"))
                    continue
                
                # 加载图片
                original = Image.open(original_path).convert('RGB')
                processed = Image.open(processed_path).convert('RGB')
                mask_gt = Image.open(mask_path).convert('L')
                
                # 转换
                original_t = transform(original).unsqueeze(0).to(device)
                processed_t = transform(processed).unsqueeze(0).to(device)
                mask_gt_t = ToTensor()(mask_gt).unsqueeze(0).to(device)
                
                # Fuse操作
                fused = processed_t * mask_gt_t + original_t * (1 - mask_gt_t)
                
                # 推理 - 模型返回7个输出，使用d0作为最终预测
                d0, d1, d2, d3, d4, d5, d6 = model(fused)
                mask_pred = torch.sigmoid(d0)  # d0是logits，需要sigmoid
                
                # 计算指标
                metrics = calculate_metrics(mask_pred, mask_gt_t)
                all_metrics.append(metrics)
                
                # 可选：保存部分结果用于可视化
                if args.save_samples and idx < args.num_save_samples:
                    save_dir = os.path.join(output_dir, f"sample_{idx+1}")
                    os.makedirs(save_dir, exist_ok=True)
                    
                    # 保存图片
                    import torchvision.transforms.functional as TF
                    TF.to_pil_image((fused[0] * 0.5 + 0.5).clamp(0, 1)).save(f"{save_dir}/fused.png")
                    TF.to_pil_image(mask_gt_t[0]).save(f"{save_dir}/mask_gt.png")
                    TF.to_pil_image(mask_pred[0].clamp(0, 1)).save(f"{save_dir}/mask_pred.png")
                    
                    # 保存二值化对比
                    pred_binary = (mask_pred[0] > 0.5).float()
                    TF.to_pil_image(pred_binary).save(f"{save_dir}/mask_pred_binary.png")
                
            except Exception as e:
                failed_images.append((img_rel_path, str(e)))
                continue
    
    print()
    print("=" * 60)
    print("验证结果")
    print("=" * 60)
    
    if not all_metrics:
        print("❌ 没有成功验证的图片！")
        return
    
    # 计算平均指标
    avg_metrics = {
        key: np.mean([m[key] for m in all_metrics])
        for key in all_metrics[0].keys()
    }
    
    # 计算标准差
    std_metrics = {
        key: np.std([m[key] for m in all_metrics])
        for key in all_metrics[0].keys()
    }
    
    print(f"成功验证: {len(all_metrics)} / {len(image_names)} 张图片")
    print()
    print("📊 平均指标:")
    print(f"  Accuracy:  {avg_metrics['accuracy']:.4f} ± {std_metrics['accuracy']:.4f}")
    print(f"  IoU:       {avg_metrics['iou']:.4f} ± {std_metrics['iou']:.4f}")
    print(f"  Precision: {avg_metrics['precision']:.4f} ± {std_metrics['precision']:.4f}")
    print(f"  Recall:    {avg_metrics['recall']:.4f} ± {std_metrics['recall']:.4f}")
    print(f"  F1 Score:  {avg_metrics['f1']:.4f} ± {std_metrics['f1']:.4f}")
    print()
    
    # 显示失败的图片
    if failed_images:
        print(f"⚠️  失败: {len(failed_images)} 张图片")
        if len(failed_images) <= 10:
            for img_name, error in failed_images:
                print(f"  - {img_name}: {error}")
        else:
            for img_name, error in failed_images[:5]:
                print(f"  - {img_name}: {error}")
            print(f"  ... 还有 {len(failed_images) - 5} 张")
        print()
    
    # 保存详细结果
    if args.save_results:
        os.makedirs(output_dir, exist_ok=True)
        result_file = os.path.join(output_dir, "validation_results.txt")
        
        with open(result_file, 'w') as f:
            f.write("=" * 60 + "\n")
            f.write("U2-Net 验证结果\n")
            f.write("=" * 60 + "\n")
            f.write(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"模型: {args.model_path}\n")
            f.write(f"数据: {args.data_root}\n")
            f.write(f"子文件夹: {args.subfolder if args.subfolder else '所有'}\n")
            f.write(f"处理类型: {args.processed_type}\n")
            f.write(f"验证图片数: {len(all_metrics)}\n")
            f.write("\n")
            f.write("平均指标:\n")
            f.write(f"  Accuracy:  {avg_metrics['accuracy']:.6f} ± {std_metrics['accuracy']:.6f}\n")
            f.write(f"  IoU:       {avg_metrics['iou']:.6f} ± {std_metrics['iou']:.6f}\n")
            f.write(f"  Precision: {avg_metrics['precision']:.6f} ± {std_metrics['precision']:.6f}\n")
            f.write(f"  Recall:    {avg_metrics['recall']:.6f} ± {std_metrics['recall']:.6f}\n")
            f.write(f"  F1 Score:  {avg_metrics['f1']:.6f} ± {std_metrics['f1']:.6f}\n")
            f.write("\n")
            
            if args.save_per_image:
                f.write("=" * 60 + "\n")
                f.write("每张图片的指标\n")
                f.write("=" * 60 + "\n")
                for img_name, metrics in zip(image_names[:len(all_metrics)], all_metrics):
                    f.write(f"\n{img_name}:\n")
                    for key, value in metrics.items():
                        f.write(f"  {key}: {value:.6f}\n")
        
        print(f"✅ 详细结果已保存到: {result_file}")
        
        if args.save_samples:
            print(f"✅ 样本图片已保存到: {output_dir}")
    
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='U2-Net模型批量验证')
    
    # 必需参数
    parser.add_argument('--model_path', type=str, required=True,
                       help='模型权重路径（如：checkpoints/.../u2net_best_acc.pth）')
    
    # 数据参数
    parser.add_argument('--data_root', type=str, default='data/mask_val_data',
                       help='验证数据根目录')
    parser.add_argument('--subfolder', type=str, default=None,
                       help='子文件夹名称（如：QF75），留空则验证所有子文件夹')
    parser.add_argument('--processed_type', type=str, default='original',
                       choices=['original', 'embedded', 'distorted'],
                       help='使用哪种处理后的图片进行验证')
    
    # 设备参数
    parser.add_argument('--device', type=str, default='cuda:0',
                       help='计算设备')
    
    # 验证参数
    parser.add_argument('--max_samples', type=int, default=None,
                       help='最大验证样本数（用于快速测试）')
    
    # 输出参数
    parser.add_argument('--output_dir', type=str, default='results/validation',
                       help='结果输出目录（默认会自动添加时间戳和模型名）')
    parser.add_argument('--model_name', type=str, default=None,
                       help='模型名称标识（用于输出目录命名，默认从模型路径提取）')
    parser.add_argument('--no_timestamp', action='store_true',
                       help='不添加时间戳（使用固定的输出目录名）')
    parser.add_argument('--save_results', action='store_true', default=True,
                       help='是否保存详细结果到文件')
    parser.add_argument('--save_per_image', action='store_true',
                       help='是否保存每张图片的详细指标')
    parser.add_argument('--save_samples', action='store_true',
                       help='是否保存部分样本图片用于可视化')
    parser.add_argument('--num_save_samples', type=int, default=10,
                       help='保存多少张样本图片')
    
    args = parser.parse_args()
    
    main(args)

