# 模型选择指南

## 📦 训练后的模型文件

训练完成后，您会在 `checkpoints/u2net_mask/<timestamp>/models/` 目录下看到多个模型文件：

```
models/
├── u2net_best_acc.pth    # ⭐ 准确率最高的模型
├── u2net_best_loss.pth   # 📉 损失最低的模型
├── u2net_latest.pth      # 💾 最新的模型
├── u2net_10000.pth       # 第10000步的模型
├── u2net_20000.pth       # 第20000步的模型
├── ...
└── u2net_100000.pth      # 最终模型（第100000步）
```

## 🤔 应该使用哪个模型？

### 🎯 推荐方案（按场景）

#### 场景1：生产环境推理
**推荐使用**: `u2net_best_acc.pth` ⭐⭐⭐

**理由**：
- ✅ 准确率最高，预测质量最好
- ✅ 误检率最低
- ✅ 最适合实际应用

**示例**：
```bash
python inference_u2net.py \
    --model_path checkpoints/u2net_mask/2025_11_24T15_30_45/models/u2net_best_acc.pth \
    --image_name test.png
```

---

#### 场景2：对比实验
**推荐对比**: `u2net_best_acc.pth` vs `u2net_best_loss.pth`

**理由**：
- 🔬 有时损失最低≠准确率最高
- 🔬 可以观察两者的差异
- 🔬 帮助理解模型训练动态

**示例**：
```bash
# 测试best_acc
python inference_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --output_dir results/best_acc

# 测试best_loss
python inference_u2net.py \
    --model_path checkpoints/.../u2net_best_loss.pth \
    --output_dir results/best_loss

# 对比结果
```

---

#### 场景3：训练被中断，想继续训练
**推荐使用**: `u2net_latest.pth`（待实现加载功能）

**理由**：
- 🔄 保存最新的训练状态
- 🔄 避免从很早的检查点重新开始
- 🔄 节省训练时间

**注意**: 当前版本尚未实现断点续训功能，这是未来的扩展方向。

---

#### 场景4：检查训练过程的某个时间点
**推荐使用**: `u2net_10000.pth`, `u2net_20000.pth` 等定期检查点

**理由**：
- 📊 分析训练曲线
- 📊 观察模型在不同阶段的表现
- 📊 诊断训练问题（过拟合、欠拟合等）

---

## 📊 模型文件对比

| 模型文件 | 优势 | 劣势 | 适用场景 |
|---------|------|------|---------|
| `best_acc.pth` | 准确率最高 | 可能不是最后几步 | ⭐ 生产推理 |
| `best_loss.pth` | 损失最低 | 准确率可能稍低 | 🔬 训练分析 |
| `latest.pth` | 最新状态 | 不一定最优 | 🔄 断点续训 |
| `100000.pth` | 训练终点 | 不一定最优 | 📝 存档参考 |
| `10000.pth`等 | 特定时间点 | 通常不是最优 | 📊 过程分析 |

## 💡 实用建议

### 1. 首选best_acc

对于大多数用户，直接使用 `u2net_best_acc.pth` 即可：

```bash
# 简单粗暴，效果最好
python inference_u2net.py \
    --model_path checkpoints/u2net_mask/*/models/u2net_best_acc.pth \
    --image_name your_image.png
```

### 2. 查看训练总结

训练结束时会输出最优模型的详细信息：

```
📊 Best Models Summary:
  ✅ Best Accuracy: 0.976543 (at step 87600)  ← 注意这个数值！
     Saved as: .../u2net_best_acc.pth
  ✅ Best Loss: 0.008234 (at step 89200)
     Saved as: .../u2net_best_loss.pth
```

**判断标准**：
- Accuracy > 0.95 ：优秀 ✅
- Accuracy > 0.90 ：良好 🆗
- Accuracy < 0.90 ：需要调优 ⚠️

### 3. 对比多个模型

如果不确定哪个最好，可以多测试几个：

```bash
# 测试best_acc
python inference_u2net.py --model_path .../u2net_best_acc.pth --image_name test.png --output_dir results/best_acc

# 测试best_loss  
python inference_u2net.py --model_path .../u2net_best_loss.pth --image_name test.png --output_dir results/best_loss

# 测试final
python inference_u2net.py --model_path .../u2net_100000.pth --image_name test.png --output_dir results/final

# 人眼对比results目录下的结果
```

### 4. 保存重要模型

如果某个模型效果特别好，建议备份：

```bash
# 复制到安全位置
cp checkpoints/u2net_mask/2025_11_24T15_30_45/models/u2net_best_acc.pth \
   saved_models/u2net_best_acc_v1.pth

# 或者重命名为有意义的名称
cp checkpoints/u2net_mask/2025_11_24T15_30_45/models/u2net_best_acc.pth \
   models/u2net_distorted_acc97.6_step87600.pth
```

## ❓ 常见问题

### Q1: best_acc和best_loss哪个更好？

**A**: 通常 `best_acc` 更好，因为：
- 准确率直接反映预测质量
- 更符合实际应用需求
- Loss是训练目标，Accuracy是应用目标

但也可以都试试，选效果最好的。

### Q2: 为什么best_acc和final模型不是同一个？

**A**: 很正常！原因：
- 最优模型通常出现在训练中期或后期某个时刻
- 继续训练可能会轻微过拟合
- 这正是我们保存best_acc的原因

### Q3: latest.pth有什么用？

**A**: 当前主要用于：
- 记录最新的训练状态
- 未来实现断点续训功能的基础
- 快速验证当前训练效果

### Q4: 定期检查点（10000, 20000...）可以删除吗？

**A**: 可以，如果：
- ✅ 已经有best_acc和best_loss
- ✅ 训练已完成且效果满意
- ✅ 不需要分析训练过程

建议保留：
- 最终模型（100000.pth）
- 最优模型（best_acc.pth, best_loss.pth）

### Q5: 如何知道我的模型是否训练好了？

**A**: 检查以下指标：

1. **准确率**（最重要）：
   - Best Accuracy > 0.95 ：很好 ✅
   - Best Accuracy > 0.90 ：可用 🆗
   - Best Accuracy < 0.90 ：不够好 ⚠️

2. **损失值**：
   - Best Loss < 0.01 ：很好 ✅
   - Best Loss < 0.05 ：可用 🆗
   - Best Loss > 0.05 ：可能需要更多训练 ⚠️

3. **TensorBoard曲线**：
   - Loss持续下降 ✅
   - Accuracy持续上升 ✅
   - 曲线趋于平缓（收敛）✅

4. **实际测试**：
   - 在真实数据上测试效果
   - 目视检查预测质量

## 🎯 总结

**最简单的使用方式**：

```bash
# 直接用best_acc，99%的情况这就是最好的选择
python inference_u2net.py \
    --model_path checkpoints/u2net_mask/<timestamp>/models/u2net_best_acc.pth \
    --image_name your_test_image.png
```

**推荐模型优先级**：

1. 🥇 `u2net_best_acc.pth` - 首选
2. 🥈 `u2net_best_loss.pth` - 备选（对比用）
3. 🥉 `u2net_latest.pth` - 特殊场景（续训）

---

**最后更新**：2025-11-24  
**版本**：v1.3

