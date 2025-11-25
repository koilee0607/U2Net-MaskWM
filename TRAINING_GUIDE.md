# 🚀 U2-Net 训练完整指南

**一站式训练指南** - 从环境配置到模型训练的完整流程

---

## 📋 目录

1. [快速开始](#快速开始)
2. [环境配置](#环境配置)
3. [数据准备](#数据准备)
4. [配置详解](#配置详解)
5. [开始训练](#开始训练)
6. [监控与日志](#监控与日志)
7. [架构与实现](#架构与实现)
8. [常见问题](#常见问题)

---

## 🎯 快速开始

**最快5分钟开始训练！**

```bash
# 1. 安装依赖
cd /home/jinli/MaskWM
pip install -r requirements.txt

# 2. 验证环境
python -c "from omegaconf import OmegaConf; from accelerate import Accelerator; print('✅ 环境正常')"

# 3. 测试数据加载
python test_dataset.py

# 4. 开始训练
python train_u2net.py --model_name u2net_QF75
```

**训练输出：**
```
checkpoints/u2net_QF75/YYYY_MM_DDTHH_MM_SS/
├── models/
│   ├── u2net_best_acc.pth      # 最高准确率模型 ⭐
│   ├── u2net_best_loss.pth     # 最低损失模型
│   ├── u2net_latest.pth        # 最新模型（断点续训）
│   ├── u2net_10000.pth         # 定期检查点
│   └── ...
├── tb_logs/                     # TensorBoard日志
├── train_log.txt               # 训练日志
└── config.yaml                 # 训练配置备份
```

---

## 🔧 环境配置

### 系统要求

| 组件 | 要求 |
|------|------|
| Python | 3.8+ |
| PyTorch | 2.0.1+ （推荐2.1.2） |
| CUDA | 11.7+ |
| GPU | 8GB+ 显存 |
| 磁盘 | 10GB+ 可用空间 |

### 安装步骤

#### 1. 安装PyTorch

**推荐：PyTorch 2.1.2（兼容性最好）**

```bash
pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu121
```

**或访问** [pytorch.org](https://pytorch.org) 选择适合您的版本。

#### 2. 安装项目依赖

```bash
cd /home/jinli/MaskWM
pip install -r requirements.txt
```

**核心依赖：**
- `omegaconf` - 配置管理
- `accelerate` - 分布式训练
- `pillow` - 图像处理
- `torchvision` - 视觉工具
- `tqdm` - 进度条
- `diffusers` - 学习率调度器

#### 3. 验证安装

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "from omegaconf import OmegaConf; print('✅ OmegaConf')"
python -c "from accelerate import Accelerator; print('✅ Accelerate')"
python -c "from PIL import Image; print('✅ Pillow')"
```

### 依赖问题排查

**问题1：NumPy版本不兼容（PyTorch 2.0.x）**
```bash
pip install "numpy<2.0"
```

**问题2：OpenCV冲突**
```bash
pip install "opencv-python>=4.5.0,<4.9.0"
```

**问题3：Transformers不兼容**
```bash
pip install "transformers>=4.30.0,<4.36.0"
```

详见：`requirements.txt` 已包含兼容版本。

---

## 📁 数据准备

### 目录结构

```
data/mask_training_data/
├── original/              # 原始图片（RGB, 256x256）
│   └── QF75/              # 子文件夹（按质量因子/类别）
│       ├── img_001.jpg
│       ├── img_002.jpg
│       └── ...
├── embedded/              # 嵌入水印的图片
│   └── QF75/
│       └── ...
├── distorted/             # 嵌入+失真的图片
│   └── QF75/
│       └── ...
└── masks/                 # 对应的mask标注（灰度, 256x256）
    └── QF75/
        ├── img_001.png    # ⚠️ mask是PNG格式
        ├── img_002.png
        └── ...
```

### 数据要求

1. **图片尺寸**：所有图片必须是 **256×256** 像素
2. **文件名一致**：各目录下同名文件对应同一张图
3. **格式要求**：
   - Original/Embedded/Distorted: `.jpg` 或 `.png`
   - Masks: `.png`（灰度图，值域0-1）
4. **子文件夹支持**：可以使用子文件夹组织数据（如QF75, QF90等）

### 检查数据

```bash
# 统计图片数量
ls data/mask_training_data/original/QF75/*.jpg | wc -l
ls data/mask_training_data/masks/QF75/*.png | wc -l

# 测试数据加载
python test_dataset.py
```

**期望输出：**
```
✅ 配置文件加载成功
✅ 数据集初始化成功
✅ 找到 XXXXX 张图片
✅ 成功加载第1个样本
```

---

## ⚙️ 配置详解

### 配置文件位置

`configs/train/train_u2net.yaml`

### 核心参数

```yaml
# 设备配置
device: "cuda:0"              # GPU编号（0, 1, 2...）或 "cpu"

# 训练参数
num_training_steps: 100000    # 总训练步数
batch_size: 16                # 批次大小（根据显存调整）
lr: 0.0001                    # 学习率
use_scheduler: cosine         # 学习率调度器

# 数据配置
dataset_path: data/mask_training_data
subfolder: QF75               # 指定训练哪个子文件夹
image_size: 256               # 图片尺寸（固定256）

# 模型保存
num_save_steps: 10000         # 每N步保存一次检查点
save_best_model: true         # 启用最优模型保存
best_model_check_interval: 100    # 每N步检查最优
save_latest_interval: 1000    # 每N步更新latest模型

# 训练策略（三阶段渐进式）
stage1_steps: 500             # 0-500步：原始图训练
stage2_steps: 1000            # 500-1000步：嵌入图训练
                              # 1000+步：失真图训练

# TensorBoard日志
use_tensorboard: true         # 启用TensorBoard
tb_log_interval: 10           # 每N步记录一次
```

### 训练策略说明

#### 标准三阶段训练
```yaml
stage1_steps: 500      # 先用原始图训练基础能力
stage2_steps: 1000     # 再用嵌入图提升鲁棒性
# stage3: 1000+        # 最后用失真图训练抗干扰
```

#### 单阶段训练（仅用原始图）
```yaml
stage1_steps: 100000   # 设置为总步数
stage2_steps: 100000   # 永不触发stage2/3
```

**使用场景：**
- 快速验证模型
- 仅关注基础定位能力
- 数据有限时

### 参数调优建议

| 参数 | 小显存 | 标准 | 大显存 |
|------|--------|------|--------|
| `batch_size` | 8 | 16 | 32 |
| `lr` | 0.0001 | 0.0001 | 0.0002 |
| `num_training_steps` | 50000 | 100000 | 200000 |

---

## 🎯 开始训练

### 基础训练命令

```bash
python train_u2net.py --model_name u2net_QF75
```

### 自定义配置训练

```bash
python train_u2net.py \
    --model_name u2net_experiment1 \
    --config configs/train/train_u2net.yaml
```

### 后台训练（推荐）

```bash
nohup python train_u2net.py --model_name u2net_QF75 > training.log 2>&1 &

# 查看日志
tail -f training.log

# 查看进程
ps aux | grep train_u2net
```

### 训练输出

**实时输出：**
```
Step 1000: 148s
  mask_loss=0.18668912895023823
  mask_pred_acc=0.7440576915740966
  mask_percentage=0.5038366088867188

Step 2000: 148s
  mask_loss=0.12032949762046337
  mask_pred_acc=0.8326035661697387
  mask_percentage=0.5035294799804687
```

**指标说明：**
- `mask_loss`: 预测损失（越小越好，目标<0.05）
- `mask_pred_acc`: 像素级准确率（越高越好，目标>0.95）
- `mask_percentage`: mask区域占比（监控数据平衡性）

---

## 📊 监控与日志

### TensorBoard可视化

**启动TensorBoard：**
```bash
tensorboard --logdir checkpoints/u2net_QF75/*/tb_logs --port 6006
```

**访问：** `http://localhost:6006`

**可视化指标：**
- `mask_loss` - 训练损失曲线
- `mask_pred_acc` - 准确率曲线
- `mask_percentage` - mask占比
- `learning_rate` - 学习率变化
- `training_stage` - 当前训练阶段

### 文本日志

**位置：** `checkpoints/u2net_QF75/*/train_log.txt`

```bash
# 实时查看
tail -f checkpoints/u2net_QF75/*/train_log.txt

# 查看最后100行
tail -n 100 checkpoints/u2net_QF75/*/train_log.txt

# 搜索最优结果
grep "Best" checkpoints/u2net_QF75/*/train_log.txt
```

### 模型检查点

| 文件 | 说明 | 使用场景 |
|------|------|---------|
| `u2net_best_acc.pth` | **最高准确率模型** | ⭐ 推理部署 |
| `u2net_best_loss.pth` | 最低损失模型 | 训练优化参考 |
| `u2net_latest.pth` | 最新模型 | 断点续训 |
| `u2net_{N}.pth` | 定期检查点 | 历史版本对比 |

---

## 🏗️ 架构与实现

### 项目结构

```
MaskWM/
├── models/
│   ├── U2Net_Model.py          # U2-Net网络架构
│   └── U2Net_Network.py        # U2-Net训练器
├── utils/
│   └── mask_loader.py          # 数据加载器
├── configs/train/
│   └── train_u2net.yaml        # 训练配置
├── train_u2net.py              # 训练主脚本
├── validate_u2net.py           # 验证脚本
└── inference_u2net.py          # 推理脚本
```

### U2-Net网络架构

**输入：** RGB图像（3通道，256×256）
**输出：** Mask预测（1通道，256×256）

**核心组件：**
- `U2NETP` - 主网络（轻量级U2-Net）
- `RSU` 模块 - 多尺度特征提取
- 6个侧输出 - 多尺度监督

**特点：**
- 参数量小（约4.7M）
- 速度快
- 精度高

### 数据加载器

**核心类：** `MaskDataset`

**关键功能：**
1. **动态阶段切换** - 无需重启训练
2. **子文件夹支持** - 灵活组织数据
3. **Fuse操作** - 模拟真实推理场景
4. **扩展名兼容** - 自动处理jpg/png差异

**Fuse操作：**
```python
fused = processed * mask + original * (1 - mask)
```

- Stage1: `processed = original` → `fused = original`
- Stage2: `processed = embedded` → `fused = embedded * mask + original * (1-mask)`
- Stage3: `processed = distorted` → `fused = distorted * mask + original * (1-mask)`

### 训练流程

```python
1. 初始化模型、优化器、数据加载器
2. 对于每个训练步：
   a. 从数据集获取 (fused, mask_gt)
   b. 前向传播：mask_pred = model(fused)
   c. 计算损失：loss = MSE(mask_pred, mask_gt)
   d. 反向传播并更新参数
   e. 计算准确率
   f. 检查是否切换阶段
   g. 保存最优模型
   h. 记录日志
3. 训练完成
```

---

## ❓ 常见问题

### Q1: CUDA out of memory

**解决方案：**
```yaml
# 在配置文件中减小batch_size
batch_size: 8  # 或 4
```

或使用CPU（速度会很慢）：
```yaml
device: "cpu"
```

### Q2: 数据加载失败

**检查步骤：**
```bash
# 1. 检查路径
ls data/mask_training_data/original/QF75/ | head

# 2. 检查子文件夹名称（Linux区分大小写！）
ls data/mask_training_data/original/

# 3. 运行诊断
python test_dataset.py
```

### Q3: 训练速度慢

**优化方法：**
1. 使用更快的GPU
2. 增加`batch_size`（如果显存允许）
3. 减少`tb_log_interval`（减少日志频率）
4. 使用SSD存储数据

### Q4: 准确率不提升

**可能原因：**
1. **学习率过高/过低** → 尝试0.0001或0.00001
2. **数据问题** → 检查mask质量
3. **需要更长训练** → 增加`num_training_steps`
4. **过拟合** → 增加训练数据或使用数据增强

### Q5: 如何恢复训练

**当前版本不支持自动恢复**，但可以手动：

1. 找到最新的检查点：
```bash
ls -lt checkpoints/u2net_QF75/*/models/u2net_latest.pth
```

2. 修改训练脚本加载模型（需要代码修改）

**推荐：** 使用`nohup`后台运行避免中断

### Q6: 文件扩展名不匹配

**问题：** Original是`.jpg`但Masks是`.png`

**解决：** ✅ 已自动处理！数据加载器会自动转换扩展名。

---

## 📚 更多资源

- **验证指南：** `VALIDATION_GUIDE.md` - 完整的模型验证流程
- **配置指南：** `CONFIGURATION_GUIDE.md` - 详细配置说明
- **模型指南：** `MODEL_GUIDE.md` - 模型选择与使用
- **快速参考：** `QUICK_REFERENCE.md` - 常用命令速查

---

## 🎉 开始训练

**完整流程（一键复制）：**

```bash
# 1. 进入项目目录
cd /home/jinli/MaskWM

# 2. 安装依赖
pip install -r requirements.txt

# 3. 验证环境
python -c "from omegaconf import OmegaConf; print('✅ 环境正常')"

# 4. 测试数据
python test_dataset.py

# 5. 开始训练
python train_u2net.py --model_name u2net_QF75

# 6. 监控训练（新终端）
tensorboard --logdir checkpoints/u2net_QF75/*/tb_logs --port 6006
```

祝训练顺利！🚀

---

**版本：** v1.5 | **更新：** 2025-11-25 | **作者：** MaskWM Team

