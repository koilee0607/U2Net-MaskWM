# ⚡ 快速参考手册

**常用命令和配置速查表**

---

## 🚀 训练命令

### 基础训练
```bash
python train_u2net.py --model_name u2net_QF75
```

### 自定义配置
```bash
python train_u2net.py \
    --model_name my_experiment \
    --config configs/train/train_u2net.yaml
```

### 后台训练
```bash
nohup python train_u2net.py --model_name u2net_QF75 > training.log 2>&1 &
tail -f training.log
```

---

## ✅ 验证命令

### 快速验证（200张）
```bash
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    --max_samples 200 \
    --device cuda:0
```

### 完整验证+样本保存
```bash
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    --save_samples \
    --num_save_samples 20 \
    --device cuda:0
```

### 后台验证
```bash
nohup python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    > validation.log 2>&1 &
```

---

## 🎨 可视化命令

### 查看样本
```bash
# 网格查看20个样本
python view_samples.py grid results/validation_* -n 20

# 查看单个样本
python view_samples.py single results/validation_*/sample_1

# 对比不同模型
python view_samples.py compare \
    results/validation_best_acc_* \
    results/validation_best_loss_*

# 保存对比图（自动保存到验证目录）
python view_samples.py grid results/validation_* -n 20 -o comparison.png
# → 保存到 results/validation_*/comparison.png
```

### TensorBoard
```bash
# 启动
tensorboard --logdir checkpoints/u2net_QF75/*/tb_logs --port 6006

# 访问
http://localhost:6006
```

---

## ⚙️ 关键配置

### configs/train/train_u2net.yaml

```yaml
# 基础配置
device: "cuda:0"              # GPU编号
num_training_steps: 100000    # 总步数
batch_size: 16                # 批次大小
lr: 0.0001                    # 学习率

# 数据配置
dataset_path: data/mask_training_data
subfolder: QF75               # 子文件夹

# 训练策略
stage1_steps: 500             # Stage1结束步数
stage2_steps: 1000            # Stage2结束步数

# TensorBoard
use_tensorboard: true
tb_log_interval: 10

# 模型保存
save_best_model: true
best_model_check_interval: 100
save_latest_interval: 1000
```

**单阶段训练（仅用original）：**
```yaml
stage1_steps: 100000
stage2_steps: 100000
```

---

## 📁 目录结构

### 数据目录
```
data/mask_training_data/
├── original/QF75/           # 原始图（.jpg）
├── embedded/QF75/           # 嵌入图
├── distorted/QF75/          # 失真图
└── masks/QF75/              # mask（.png）
```

### 输出目录
```
checkpoints/u2net_QF75/YYYY_MM_DDTHH_MM_SS/
├── models/
│   ├── u2net_best_acc.pth   # 最高准确率 ⭐
│   ├── u2net_best_loss.pth  # 最低损失
│   ├── u2net_latest.pth     # 最新
│   └── u2net_10000.pth      # 定期保存
├── tb_logs/                 # TensorBoard日志
├── train_log.txt            # 训练日志
└── config.yaml              # 配置备份
```

---

## 🔧 常用操作

### 环境检查
```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "from omegaconf import OmegaConf; print('✅ OmegaConf')"
python test_dataset.py
```

### 数据检查
```bash
# 统计图片数量
ls data/mask_training_data/original/QF75/*.jpg | wc -l
ls data/mask_training_data/masks/QF75/*.png | wc -l

# 检查子文件夹
ls data/mask_training_data/original/
```

### 查看结果
```bash
# 训练日志
tail -f checkpoints/u2net_QF75/*/train_log.txt

# 最优模型
ls -lh checkpoints/u2net_QF75/*/models/u2net_best_*.pth

# 验证结果
cat results/validation_*/validation_results.txt
```

### 清理
```bash
# 删除旧的验证结果
ls -t results/validation_* -d | tail -n +11 | xargs rm -rf

# 删除中间checkpoint（保留best和latest）
find checkpoints/ -name "u2net_[0-9]*.pth" -delete
```

---

## 💡 参数调优

### Batch Size
| 显存 | 推荐值 |
|------|--------|
| 8GB  | 8      |
| 16GB | 16     |
| 24GB | 32     |

### 训练步数
| 场景 | 推荐值 |
|------|--------|
| 快速实验 | 10,000 |
| 标准训练 | 100,000 |
| 大规模训练 | 200,000 |

### 样本保存
| 场景 | 推荐数量 |
|------|---------|
| 快速检查 | 5-10 |
| 日常验证 | 10-20 |
| 详细分析 | 50-100 |

---

## 🐛 故障排除

### CUDA out of memory
```yaml
batch_size: 8  # 减小批次
```

### FileNotFoundError
```bash
# 检查路径
ls data/mask_training_data/original/QF75/
python test_dataset.py
```

### 训练速度慢
```yaml
tb_log_interval: 50  # 减少日志频率
```

### 准确率不提升
- 检查数据质量
- 尝试不同学习率（0.00001 或 0.0002）
- 增加训练步数
- 检查是否过拟合

---

## 📚 完整文档

- **训练详解：** `TRAINING_GUIDE.md`
- **验证详解：** `VALIDATION_GUIDE.md`
- **配置详解：** `CONFIGURATION_GUIDE.md`
- **模型选择：** `MODEL_GUIDE.md`

---

## 🎯 典型工作流

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 测试数据
python test_dataset.py

# 3. 开始训练
python train_u2net.py --model_name u2net_QF75

# 4. 监控训练（新终端）
tensorboard --logdir checkpoints/u2net_QF75/*/tb_logs --port 6006

# 5. 训练完成后验证
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --save_samples --num_save_samples 20

# 6. 查看样本
python view_samples.py grid results/validation_* -n 20
```

---

**版本：** v2.0 | **更新：** 2025-11-25

