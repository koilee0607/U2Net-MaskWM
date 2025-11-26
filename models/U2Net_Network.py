import torch
import torch.nn as nn
import torch.nn.functional as F
from diffusers.optimization import get_scheduler
from .U2Net_Model import U2NETP


class BCEIoULoss(nn.Module):
    """Combined BCE and IoU Loss for U2-Net
    
    This is the loss function used in the original U2-Net paper.
    BCE Loss: pixel-wise binary classification
    IoU Loss: region-level segmentation quality
    """
    def __init__(self):
        super(BCEIoULoss, self).__init__()
        
    def bce_loss(self, pred, target):
        """Binary Cross Entropy Loss"""
        return F.binary_cross_entropy_with_logits(pred, target, reduction='mean')
    
    def iou_loss(self, pred, target):
        """IoU (Intersection over Union) Loss"""
        pred = torch.sigmoid(pred)
        inter = (pred * target).sum(dim=(2, 3))
        union = (pred + target).sum(dim=(2, 3)) - inter
        iou = (inter + 1) / (union + 1)
        return 1 - iou.mean()
    
    def forward(self, pred, target):
        """Combined BCE + IoU Loss"""
        bce = self.bce_loss(pred, target)
        iou = self.iou_loss(pred, target)
        return bce + iou


class U2NetTrainer:
    def __init__(self, device, lr, num_training_steps, use_scheduler="cosine"):
        self.device = device
        self.u2net = U2NETP(in_ch=3, out_ch=1).to(device)
        
        # 优化器
        self.optimizer = torch.optim.AdamW(self.u2net.parameters(), lr=lr)
        
        # 学习率调度器
        if use_scheduler:
            self.scheduler = get_scheduler(
                use_scheduler,
                optimizer=self.optimizer,
                num_warmup_steps=int(num_training_steps * 0.02),
                num_training_steps=num_training_steps,
            )
        self.use_scheduler = use_scheduler
        
        # 损失函数 - 使用BCE + IoU Loss（原始U2-Net）
        self.criterion = BCEIoULoss().to(device)
    
    def train(self, fused_images, masks_gt):
        self.u2net.train()
        
        with torch.enable_grad():
            fused_images = fused_images.to(self.device)
            masks_gt = masks_gt.to(self.device)
            
            # 前向传播 - 获取所有side outputs
            d0, d1, d2, d3, d4, d5, d6 = self.u2net(fused_images)
            
            # 计算多尺度损失（深度监督，原始U2-Net）
            loss0 = self.criterion(d0, masks_gt)
            loss1 = self.criterion(d1, masks_gt)
            loss2 = self.criterion(d2, masks_gt)
            loss3 = self.criterion(d3, masks_gt)
            loss4 = self.criterion(d4, masks_gt)
            loss5 = self.criterion(d5, masks_gt)
            loss6 = self.criterion(d6, masks_gt)
            
            # 总损失（所有side outputs的加权和）
            loss = loss0 + loss1 + loss2 + loss3 + loss4 + loss5 + loss6
            
            # 反向传播
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            if self.use_scheduler:
                self.scheduler.step()
        
        # 计算准确率（使用最终输出d0，需要sigmoid）
        d0_sigmoid = torch.sigmoid(d0)
        mask_pred_acc = (masks_gt.gt(0.5) == d0_sigmoid.gt(0.5)).float().mean().item()
        
        # 返回详细损失信息（用于监控和TensorBoard）
        return {
            "mask_loss": loss.item(),
            "mask_pred_acc": mask_pred_acc,
            "loss0": loss0.item(),
            "loss1": loss1.item(),
            "loss2": loss2.item(),
            "loss3": loss3.item(),
            "loss4": loss4.item(),
            "loss5": loss5.item(),
            "loss6": loss6.item(),
        }
    
    def save_model(self, path):
        torch.save(self.u2net.state_dict(), path)
    
    def load_model(self, path):
        self.u2net.load_state_dict(torch.load(path, map_location='cpu'))
