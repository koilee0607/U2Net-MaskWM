import os
import torch
import argparse
from PIL import Image
import torch.nn.functional as F
from torchvision.transforms import Compose, ToTensor, Normalize
import torchvision.transforms.functional as TF
from models.U2Net_Model import U2NETP


def calculate_iou(pred, target):
    """计算IoU"""
    pred = pred.gt(0.5).float()
    target = target.gt(0.5).float()
    
    intersection = (pred * target).sum()
    union = pred.sum() + target.sum() - intersection
    iou = (intersection / (union + 1e-8)).item()
    
    return iou


def main(args):
    device = args.device
    
    # 加载模型
    model = U2NETP(in_ch=3, out_ch=1).to(device)
    model.load_state_dict(torch.load(args.model_path, map_location=device))
    model.eval()
    
    # 图像变换
    transform = Compose([
        ToTensor(),
        Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
    ])
    
    # 读取测试数据
    original = Image.open(os.path.join(args.data_root, 'original', args.image_name)).convert('RGB')
    processed = Image.open(os.path.join(args.data_root, args.processed_type, args.image_name)).convert('RGB')
    mask_gt = Image.open(os.path.join(args.data_root, 'masks', args.image_name)).convert('L')
    
    # 转换
    original_t = transform(original).unsqueeze(0).to(device)
    processed_t = transform(processed).unsqueeze(0).to(device)
    mask_gt_t = ToTensor()(mask_gt).unsqueeze(0).to(device)
    
    # Fuse
    fused = processed_t * mask_gt_t + original_t * (1 - mask_gt_t)
    
    # 推理 - 模型返回7个输出，使用d0作为最终预测
    with torch.no_grad():
        d0, d1, d2, d3, d4, d5, d6 = model(fused)
        mask_pred = torch.sigmoid(d0)  # d0是logits，需要sigmoid
    
    # 计算指标
    iou = calculate_iou(mask_pred, mask_gt_t)
    accuracy = (mask_pred.gt(0.5) == mask_gt_t.gt(0.5)).float().mean().item()
    
    print(f"IoU: {iou:.4f}, Accuracy: {accuracy:.4f}")
    
    # 保存结果
    os.makedirs(args.output_dir, exist_ok=True)
    TF.to_pil_image((fused[0] * 0.5 + 0.5).clamp(0, 1)).save(f"{args.output_dir}/fused.png")
    TF.to_pil_image(mask_gt_t[0]).save(f"{args.output_dir}/mask_gt.png")
    TF.to_pil_image(mask_pred[0].clamp(0, 1)).save(f"{args.output_dir}/mask_pred.png")
    
    print(f"Results saved to {args.output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--device', type=str, default='cuda:0')
    parser.add_argument('--model_path', type=str, required=True)
    parser.add_argument('--data_root', type=str, default='data/mask_training_data')
    parser.add_argument('--processed_type', type=str, default='distorted', 
                       choices=['original', 'embedded', 'distorted'])
    parser.add_argument('--image_name', type=str, required=True)
    parser.add_argument('--output_dir', type=str, default='results/u2net_inference')
    args = parser.parse_args()
    main(args)
