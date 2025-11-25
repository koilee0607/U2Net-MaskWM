# v1.3 快速参考 - 最优模型保存

## 🎉 新功能速览

训练过程中自动保存三种最优模型：
- ⭐ **best_acc** - 准确率最高（推荐推理）
- 📉 **best_loss** - 损失最低（供分析）
- 💾 **latest** - 最新模型（用于续训）

## 📁 文件位置

```
checkpoints/u2net_mask/<timestamp>/models/
├── u2net_best_acc.pth    ← 🎯 用这个！
├── u2net_best_loss.pth
├── u2net_latest.pth
├── u2net_10000.pth
└── ...
```

## ⚙️ 配置选项

在 `configs/train/train_u2net.yaml`：

```yaml
# 最优模型保存策略
save_best_model: true           # 启用/禁用
best_model_check_interval: 100  # 检查频率
save_latest_interval: 1000      # latest更新频率
```

## 🚀 训练命令（不变）

```bash
python train_u2net.py \
    --model_name u2net_mask \
    --config_path configs/train/train_u2net.yaml
```

## 📊 训练时的输出

**发现更优模型时：**
```
✨ New best accuracy model saved! Acc: 0.965432 at step 2300
✨ New best loss model saved! Loss: 0.011234 at step 2500
💾 Latest model updated at step 3000
```

**训练结束时：**
```
============================================================
Training Completed!
============================================================
Final model: .../u2net_100000.pth

📊 Best Models Summary:
  ✅ Best Accuracy: 0.976543 (at step 87600)
     Saved as: .../u2net_best_acc.pth
  ✅ Best Loss: 0.008234 (at step 89200)
     Saved as: .../u2net_best_loss.pth
  ✅ Latest Model: .../u2net_latest.pth
============================================================
```

## 🎯 推理使用

**推荐方式（使用best_acc）：**
```bash
python inference_u2net.py \
    --model_path checkpoints/u2net_mask/<timestamp>/models/u2net_best_acc.pth \
    --image_name test.png
```

## 💡 快速决策

**该用哪个模型？**
- ✅ 生产推理 → `best_acc.pth`
- 🔬 对比实验 → `best_acc.pth` vs `best_loss.pth`
- 🔄 断点续训 → `latest.pth`（待实现加载功能）

## 📈 TensorBoard新增

在 TensorBoard 中可以看到：
- `Best/accuracy` - 历史最优准确率曲线
- `Best/loss` - 历史最优损失曲线

```bash
tensorboard --logdir=checkpoints/u2net_mask
```

## ⚠️ 注意事项

1. **checkpoints/文件夹会自动创建**，无需手动创建
2. **最优模型文件会被覆盖**，保留的永远是当前最优
3. **检查间隔设置**：太小会增加I/O开销，太大可能错过最优点
4. **断点续训功能**：当前版本未实现，v1.4计划支持

## 📚 详细文档

- 完整说明：`U2Net独立训练改造-完整文档.md`
- 更新日志：`CHANGELOG.md`（查看v1.3部分）
- 优化总结：`OPTIMIZATION_v1.3_SUMMARY.md`
- 模型选择：`MODEL_SELECTION_GUIDE.md` ⭐

## 🔧 调优建议

### 如果训练很快（小数据集）
```yaml
best_model_check_interval: 10   # 更频繁检查
save_latest_interval: 100       # 更频繁更新
```

### 如果训练很慢（大数据集/慢GPU）
```yaml
best_model_check_interval: 500  # 降低检查频率
save_latest_interval: 5000      # 降低更新频率
```

### 如果不需要最优模型保存
```yaml
save_best_model: false
```

## ✨ 版本信息

- **当前版本**：v1.3
- **发布日期**：2025-11-24
- **主要改进**：最优模型自动保存

---

**更多信息请查看完整文档！**

