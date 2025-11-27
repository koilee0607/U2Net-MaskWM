import os
import argparse
import time
import torch
from tqdm import tqdm
from accelerate.utils import set_seed
from omegaconf import OmegaConf
from torch.utils.data import DataLoader
from torch.utils.tensorboard import SummaryWriter
from models.U2Net_Network import U2NetTrainer
from utils.mask_loader import MaskDataset


def main(args):
    set_seed(21)
    config = OmegaConf.load(args.config_path)
    
    # 创建保存目录
    result_folder = os.path.join("checkpoints", args.model_name, 
                                 time.strftime("%Y_%m_%dT%H_%M_%S", time.localtime()))
    os.makedirs(f"{result_folder}/models", exist_ok=True)
    
    # 保存配置
    OmegaConf.save(config, os.path.join(result_folder, "train_config.yaml"))
    
    # 获取subfolder配置（如果有）
    subfolder = config.get('subfolder', None)
    if subfolder:
        subfolder = subfolder.strip()  # 去除空格
        if not subfolder:  # 如果是空字符串，设为None
            subfolder = None
    
    # 创建数据集和dataloader（初始为stage1）
    dataset = MaskDataset(data_root=config.dataset_path, stage='stage1', subfolder=subfolder)
    dataloader = DataLoader(
        dataset,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=8,
        pin_memory=True,
        drop_last=True
    )
    
    # 创建训练器
    loss_type = config.get('loss_type', 'bce')  # 默认使用纯BCE（原始U2-Net标准）
    trainer = U2NetTrainer(
        device=config.device,
        lr=config.lr,
        num_training_steps=config.num_training_steps,
        use_scheduler=config.use_scheduler,
        loss_type=loss_type
    )
    
    print(f"U2-Net parameters: {sum(p.numel() for p in trainer.u2net.parameters()) / 1e6:.1f}M")
    
    # 获取阶段切换配置
    stage1_end = config.get('stage1_steps', 500)
    stage2_end = config.get('stage2_steps', 1000)
    
    # 初始化TensorBoard（如果启用）
    use_tensorboard = config.get('use_tensorboard', True)
    tb_log_interval = config.get('tb_log_interval', 10)
    
    if use_tensorboard:
        tb_writer = SummaryWriter(log_dir=f"{result_folder}/tensorboard")
        print(f"TensorBoard logging enabled. Log directory: {result_folder}/tensorboard")
        print(f"To view logs, run: tensorboard --logdir={result_folder}/tensorboard")
    else:
        tb_writer = None
        print("TensorBoard logging disabled")
    
    print(f"\nTraining stages:")
    print(f"  Stage 1 (original): steps 1-{stage1_end}")
    print(f"  Stage 2 (embedded): steps {stage1_end+1}-{stage2_end}")
    print(f"  Stage 3 (distorted): steps {stage2_end+1}+")
    
    # 最优模型保存配置
    save_best = config.get('save_best_model', True)
    best_check_interval = config.get('best_model_check_interval', 100)
    latest_interval = config.get('save_latest_interval', 1000)
    
    if save_best:
        print(f"\nBest model tracking enabled:")
        print(f"  - Checking every {best_check_interval} steps")
        print(f"  - Saving: best_acc, best_loss, latest")
    
    print("\nStart training:\n")
    
    # 训练循环
    num = 0
    running_result = {"mask_loss": 0.0, "mask_pred_acc": 0.0, "mask_percentage": 0.0}
    start_time = time.time()
    
    # 最优模型追踪
    best_acc = 0.0
    best_loss = float('inf')
    best_acc_step = 0
    best_loss_step = 0
    
    # 创建日志文件
    with open(f"{result_folder}/train_log.txt", "w") as f:
        f.write(f"Training started at {time.strftime('%Y/%m/%d %H:%M:%S', time.localtime())}\n")
        f.write(f"Stage 1 (original): steps 1-{stage1_end}\n")
        f.write(f"Stage 2 (embedded): steps {stage1_end+1}-{stage2_end}\n")
        f.write(f"Stage 3 (distorted): steps {stage2_end+1}+\n")
        if save_best:
            f.write(f"Best model tracking: enabled (check every {best_check_interval} steps)\n")
        f.write("\n")
    
    while True:
        for fused_images, masks_gt in tqdm(dataloader):
            num += 1
            
            # 阶段切换逻辑（从配置文件读取切换步数）
            if num == stage1_end + 1:
                print(f"\nSwitching to stage2 (embedded images) at step {num}\n")
                dataset.set_stage('stage2')
                if tb_writer:
                    tb_writer.add_text('Training/Stage', 'Stage 2: Embedded Images', num)
            elif num == stage2_end + 1:
                print(f"\nSwitching to stage3 (distorted images) at step {num}\n")
                dataset.set_stage('stage3')
                if tb_writer:
                    tb_writer.add_text('Training/Stage', 'Stage 3: Distorted Images', num)
            
            # 训练
            result = trainer.train(fused_images, masks_gt)
            result["mask_percentage"] = masks_gt.mean().item()
            result["step"] = num
            
            # 累积结果
            for key in ["mask_loss", "mask_pred_acc", "mask_percentage"]:
                running_result[key] += result[key]
            
            # 最优模型保存（每N步检查一次，避免频繁I/O）
            if save_best and num % best_check_interval == 0:
                # 检查并保存准确率最高的模型
                if result["mask_pred_acc"] > best_acc:
                    best_acc = result["mask_pred_acc"]
                    best_acc_step = num
                    save_path = f"{result_folder}/models/u2net_best_acc.pth"
                    trainer.save_model(save_path)
                    print(f"✨ New best accuracy model saved! Acc: {best_acc:.6f} at step {num}")
                    
                    # TensorBoard记录最优准确率
                    if tb_writer:
                        tb_writer.add_scalar('Best/accuracy', best_acc, num)
                
                # 检查并保存损失最低的模型
                if result["mask_loss"] < best_loss:
                    best_loss = result["mask_loss"]
                    best_loss_step = num
                    save_path = f"{result_folder}/models/u2net_best_loss.pth"
                    trainer.save_model(save_path)
                    print(f"✨ New best loss model saved! Loss: {best_loss:.6f} at step {num}")
                    
                    # TensorBoard记录最优损失
                    if tb_writer:
                        tb_writer.add_scalar('Best/loss', best_loss, num)
            
            # 保存最新模型（用于断点续训）
            if save_best and num % latest_interval == 0:
                save_path = f"{result_folder}/models/u2net_latest.pth"
                trainer.save_model(save_path)
                print(f"💾 Latest model updated at step {num}")
            
            # TensorBoard记录（每N步记录一次）
            if tb_writer and num % tb_log_interval == 0:
                # 记录总损失
                tb_writer.add_scalar('Loss/total_loss', result["mask_loss"], num)
                
                # 记录每个side output的损失（深度监督）
                tb_writer.add_scalar('Loss/loss0_final', result["loss0"], num)
                tb_writer.add_scalar('Loss/loss1', result["loss1"], num)
                tb_writer.add_scalar('Loss/loss2', result["loss2"], num)
                tb_writer.add_scalar('Loss/loss3', result["loss3"], num)
                tb_writer.add_scalar('Loss/loss4', result["loss4"], num)
                tb_writer.add_scalar('Loss/loss5', result["loss5"], num)
                tb_writer.add_scalar('Loss/loss6', result["loss6"], num)
                
                # 记录指标
                tb_writer.add_scalar('Metrics/mask_pred_acc', result["mask_pred_acc"], num)
                tb_writer.add_scalar('Metrics/mask_percentage', result["mask_percentage"], num)
                
                # 记录学习率
                current_lr = trainer.optimizer.param_groups[0]['lr']
                tb_writer.add_scalar('Training/learning_rate', current_lr, num)
                
                # 记录当前训练阶段
                if num <= stage1_end:
                    current_stage = 1
                elif num <= stage2_end:
                    current_stage = 2
                else:
                    current_stage = 3
                tb_writer.add_scalar('Training/stage', current_stage, num)
            
            # 每10步打印一次
            if num % 10 == 0:
                print(f"\nStep {num}: {result}\n")
            
            # 每1000步记录日志
            if num % 1000 == 0:
                content = f"\nStep {num}: {int(time.time() - start_time)}s\n"
                for key in running_result:
                    content += f"  {key}={running_result[key] / 1000}\n"
                
                with open(f"{result_folder}/train_log.txt", "a") as f:
                    f.write(content)
                print(content)
                
                # 重置统计
                running_result = {"mask_loss": 0.0, "mask_pred_acc": 0.0, "mask_percentage": 0.0}
                start_time = time.time()
            
            # 保存模型
            if num % config.num_save_steps == 0:
                save_path = f"{result_folder}/models/u2net_{num}.pth"
                trainer.save_model(save_path)
                print(f"Model saved to {save_path}")
            
            # 训练完成
            if num >= config.num_training_steps:
                save_path = f"{result_folder}/models/u2net_{num}.pth"
                trainer.save_model(save_path)
                
                # 输出最优模型总结
                print("\n" + "="*60)
                print("Training Completed!")
                print("="*60)
                print(f"Final model: {save_path}")
                
                if save_best:
                    print(f"\n📊 Best Models Summary:")
                    print(f"  ✅ Best Accuracy: {best_acc:.6f} (at step {best_acc_step})")
                    print(f"     Saved as: {result_folder}/models/u2net_best_acc.pth")
                    print(f"  ✅ Best Loss: {best_loss:.6f} (at step {best_loss_step})")
                    print(f"     Saved as: {result_folder}/models/u2net_best_loss.pth")
                    print(f"  ✅ Latest Model: {result_folder}/models/u2net_latest.pth")
                    
                    # 写入日志文件
                    with open(f"{result_folder}/train_log.txt", "a") as f:
                        f.write("\n" + "="*60 + "\n")
                        f.write("Training Completed!\n")
                        f.write("="*60 + "\n")
                        f.write(f"Best Accuracy: {best_acc:.6f} (at step {best_acc_step})\n")
                        f.write(f"Best Loss: {best_loss:.6f} (at step {best_loss_step})\n")
                
                # 关闭TensorBoard writer
                if tb_writer:
                    tb_writer.close()
                    print(f"\n📊 TensorBoard logs saved to {result_folder}/tensorboard")
                
                print("="*60 + "\n")
                return
        
        # 如果dataloader遍历完一个epoch后仍未达到训练步数，继续下一个epoch


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--model_name', type=str, default='u2net_mask')
    parser.add_argument('--config_path', type=str, default='configs/train/train_u2net.yaml')
    args = parser.parse_args()
    main(args)
