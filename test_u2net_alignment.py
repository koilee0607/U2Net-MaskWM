#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
U2-Net对齐测试脚本
测试BCE+IoU损失函数和多输出深度监督是否正确实现
"""

import torch
from models.U2Net_Network import BCEIoULoss, U2NetTrainer
from models.U2Net_Model import U2NETP


def test_loss_function():
    """测试BCE+IoU损失函数"""
    print("=" * 60)
    print("测试1: BCE+IoU损失函数")
    print("=" * 60)
    
    loss_fn = BCEIoULoss()
    
    # 创建测试数据
    pred = torch.randn(2, 1, 256, 256)  # logits
    target = torch.randint(0, 2, (2, 1, 256, 256)).float()
    
    # 计算损失
    loss = loss_fn(pred, target)
    
    print(f"✅ BCE+IoU Loss 计算成功")
    print(f"   Loss value: {loss.item():.6f}")
    print(f"   Loss should be non-negative: {loss.item() >= 0}")
    
    # 测试BCE部分
    bce = loss_fn.bce_loss(pred, target)
    print(f"   BCE component: {bce.item():.6f}")
    
    # 测试IoU部分
    iou = loss_fn.iou_loss(pred, target)
    print(f"   IoU component: {iou.item():.6f}")
    
    assert loss.item() >= 0, "❌ Loss should be non-negative"
    print("\n✅ 损失函数测试通过！\n")
    return True


def test_multi_output():
    """测试多输出深度监督"""
    print("=" * 60)
    print("测试2: 多输出深度监督")
    print("=" * 60)
    
    model = U2NETP(in_ch=3, out_ch=1)
    model.eval()
    
    # 创建测试输入
    x = torch.randn(2, 3, 256, 256)
    
    # 前向传播
    with torch.no_grad():
        outputs = model(x)
    
    # 检查输出数量
    assert len(outputs) == 7, f"❌ Should return 7 outputs, got {len(outputs)}"
    print(f"✅ 模型返回 {len(outputs)} 个输出（d0-d6）")
    
    # 检查每个输出的shape
    for i, out in enumerate(outputs):
        print(f"   Output d{i}: {out.shape}")
        assert out.shape == (2, 1, 256, 256), f"❌ d{i} shape mismatch"
    
    print("\n✅ 多输出测试通过！\n")
    return True


def test_trainer():
    """测试训练器"""
    print("=" * 60)
    print("测试3: U2NetTrainer深度监督训练")
    print("=" * 60)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"使用设备: {device}")
    
    # 创建训练器
    trainer = U2NetTrainer(
        device=device,
        lr=0.0001,
        num_training_steps=1000,
        use_scheduler=False
    )
    
    # 创建测试数据
    fused_images = torch.randn(2, 3, 256, 256)
    masks_gt = torch.randint(0, 2, (2, 1, 256, 256)).float()
    
    # 训练一步
    result = trainer.train(fused_images, masks_gt)
    
    # 检查返回的结果
    required_keys = ["mask_loss", "mask_pred_acc", "loss0", "loss1", "loss2", 
                     "loss3", "loss4", "loss5", "loss6"]
    
    print("✅ 训练一步成功！")
    print("\n返回的指标:")
    for key in required_keys:
        assert key in result, f"❌ Missing key: {key}"
        print(f"   {key}: {result[key]:.6f}")
    
    # 检查总损失是否约等于各个损失之和
    total_loss = result["mask_loss"]
    sum_losses = sum(result[f"loss{i}"] for i in range(7))
    print(f"\n总损失: {total_loss:.6f}")
    print(f"各损失之和: {sum_losses:.6f}")
    print(f"差异: {abs(total_loss - sum_losses):.6f}")
    
    assert abs(total_loss - sum_losses) < 1e-5, "❌ 总损失应等于各损失之和"
    
    print("\n✅ 训练器测试通过！\n")
    return True


def test_inference():
    """测试推理（模拟）"""
    print("=" * 60)
    print("测试4: 推理输出处理")
    print("=" * 60)
    
    model = U2NETP(in_ch=3, out_ch=1)
    model.eval()
    
    # 创建测试输入
    x = torch.randn(1, 3, 256, 256)
    
    # 推理
    with torch.no_grad():
        d0, d1, d2, d3, d4, d5, d6 = model(x)
        mask_pred = torch.sigmoid(d0)  # 使用sigmoid
    
    print("✅ 推理成功！")
    print(f"   d0 shape: {d0.shape}")
    print(f"   d0 range (logits): [{d0.min():.3f}, {d0.max():.3f}]")
    print(f"   mask_pred range (sigmoid): [{mask_pred.min():.3f}, {mask_pred.max():.3f}]")
    
    assert mask_pred.min() >= 0 and mask_pred.max() <= 1, "❌ Sigmoid输出应在[0,1]范围"
    
    print("\n✅ 推理测试通过！\n")
    return True


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print(" U2-Net对齐原始实现 - 测试套件")
    print("=" * 60 + "\n")
    
    tests = [
        ("BCE+IoU损失函数", test_loss_function),
        ("多输出深度监督", test_multi_output),
        ("训练器", test_trainer),
        ("推理输出处理", test_inference),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"❌ 测试失败: {name}")
            print(f"   错误: {str(e)}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # 打印总结
    print("\n" + "=" * 60)
    print(" 测试总结")
    print("=" * 60)
    
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{status} - {name}")
    
    all_passed = all(success for _, success in results)
    
    if all_passed:
        print("\n" + "=" * 60)
        print("🎉 所有测试通过！可以开始训练。")
        print("=" * 60)
        print("\n建议的下一步:")
        print("1. 小规模训练测试（100-1000步）:")
        print("   python train_u2net.py --model_name u2net_aligned_test")
        print("\n2. 监控TensorBoard查看7个loss:")
        print("   tensorboard --logdir=checkpoints/u2net_aligned_test")
        print("\n3. 完整训练（如果测试成功）:")
        print("   python train_u2net.py --model_name u2net_aligned")
        print("=" * 60 + "\n")
    else:
        print("\n❌ 有测试失败，请检查代码修改。\n")
    
    return all_passed


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)

