import torch
import torch.nn as nn
from diffusers.optimization import get_scheduler
from .U2Net_Model import U2NETP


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
        
        # 损失函数
        self.criterion_MSE = nn.MSELoss().to(device)
    
    def train(self, fused_images, masks_gt):
        self.u2net.train()
        
        with torch.enable_grad():
            fused_images = fused_images.to(self.device)
            masks_gt = masks_gt.to(self.device)
            
            # 前向传播
            mask_pred = self.u2net(fused_images)
            
            # 计算损失
            loss = self.criterion_MSE(mask_pred, masks_gt)
            
            # 反向传播
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            if self.use_scheduler:
                self.scheduler.step()
        
        # 计算准确率
        mask_pred_acc = (masks_gt.gt(0.5) == mask_pred.gt(0.5)).float().mean().item()
        
        return {
            "mask_loss": loss.item(),
            "mask_pred_acc": mask_pred_acc,
        }
    
    def save_model(self, path):
        torch.save(self.u2net.state_dict(), path)
    
    def load_model(self, path):
        self.u2net.load_state_dict(torch.load(path, map_location='cpu'))
