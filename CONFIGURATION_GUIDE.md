# ⚙️ 配置与功能详解

**完整配置指南** - 数据组织、配置参数、TensorBoard使用

---

## 📋 目录

1. [配置文件详解](#配置文件详解)
2. [数据组织](#数据组织)
3. [TensorBoard使用](#tensorboard使用)
4. [高级配置](#高级配置)

---

## 📝 配置文件详解

### 配置文件位置

`configs/train/train_u2net.yaml`

### 完整配置示例

```yaml
# ==================== 基础配置 ====================
device: "cuda:0"                      # GPU编号或"cpu"
num_training_steps: 100000            # 总训练步数
batch_size: 16                        # 批次大小
lr: 0.0001                           # 学习率
use_scheduler: cosine                 # 学习率调度器(cosine/linear/constant)
image_size: 256                       # 图片尺寸（固定256）

# ==================== 数据配置 ====================
dataset_path: data/mask_training_data # 数据根目录
subfolder: QF75                       # 子文件夹（可选）

# ==================== 模型保存 ====================
num_save_steps: 10000                # 定期保存间隔
save_best_model: true                # 启用最优模型保存
best_model_check_interval: 100       # 检查最优模型的间隔
save_latest_interval: 1000           # 更新latest模型的间隔

# ==================== 训练策略 ====================
stage1_steps: 500                    # Stage1结束步数
stage2_steps: 1000                   # Stage2结束步数
# stage3: 1000步之后（自动）

# ==================== TensorBoard ====================
use_tensorboard: true                # 启用TensorBoard
tb_log_interval: 10                  # 记录间隔（每N步）
```

### 参数详细说明

#### 基础参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `device` | string | "cuda:0" | 训练设备（cuda:N或cpu） |
| `num_training_steps` | int | 100000 | 总训练步数 |
| `batch_size` | int | 16 | 每批次图片数量 |
| `lr` | float | 0.0001 | 初始学习率 |
| `use_scheduler` | string | "cosine" | 学习率调度器类型 |
| `image_size` | int | 256 | 图片尺寸（不要修改） |

**batch_size调整建议：**
- 8GB显存：`batch_size: 8`
- 16GB显存：`batch_size: 16`
- 24GB显存：`batch_size: 32`
- 48GB显存：`batch_size: 64`

**学习率调度器选择：**
- `cosine`（推荐）：余弦退火，平滑下降
- `linear`：线性下降
- `constant`：固定学习率

#### 数据参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `dataset_path` | string | data/mask_training_data | 数据集根目录 |
| `subfolder` | string | null | 指定训练的子文件夹 |

**subfolder使用：**
- 留空或null：使用所有子文件夹的图片
- 指定名称（如"QF75"）：只使用该子文件夹

#### 模型保存参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `num_save_steps` | int | 10000 | 每N步保存一次checkpoint |
| `save_best_model` | bool | true | 是否保存最优模型 |
| `best_model_check_interval` | int | 100 | 每N步检查一次最优 |
| `save_latest_interval` | int | 1000 | 每N步更新latest模型 |

**保存的模型：**
- `u2net_{N}.pth`：每`num_save_steps`步保存
- `u2net_best_acc.pth`：最高准确率模型 ⭐
- `u2net_best_loss.pth`：最低损失模型
- `u2net_latest.pth`：最新模型（用于恢复）

#### 训练策略参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `stage1_steps` | int | 500 | Stage1结束步数 |
| `stage2_steps` | int | 1000 | Stage2结束步数 |

**三阶段训练：**
```
步数范围       | 阶段   | 使用数据
0-500         | Stage1 | original/（原始图）
500-1000      | Stage2 | embedded/（嵌入图）
1000+         | Stage3 | distorted/（失真图）
```

**单阶段训练（仅用original）：**
```yaml
stage1_steps: 100000    # 设置为总步数
stage2_steps: 100000    # 永不触发stage2
```

#### TensorBoard参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `use_tensorboard` | bool | true | 是否启用TensorBoard |
| `tb_log_interval` | int | 10 | 每N步记录一次 |

---

## 📁 数据组织

### 基础目录结构

```
data/mask_training_data/
├── original/              # 原始图片
├── embedded/              # 嵌入水印的图片
├── distorted/             # 嵌入+失真的图片
└── masks/                 # mask标注
```

### 子文件夹支持

**目的：** 按质量因子、类别等组织不同的数据集

**支持的结构：**
```
data/mask_training_data/
├── original/
│   ├── QF75/              # JPEG质量75
│   │   ├── img_001.jpg
│   │   └── ...
│   ├── QF90/              # JPEG质量90
│   │   └── ...
│   └── QF95/              # JPEG质量95
│       └── ...
├── embedded/
│   ├── QF75/
│   ├── QF90/
│   └── QF95/
├── distorted/
│   ├── QF75/
│   ├── QF90/
│   └── QF95/
└── masks/
    ├── QF75/              # ⚠️ 注意：mask是PNG格式
    │   ├── img_001.png
    │   └── ...
    ├── QF90/
    └── QF95/
```

### 子文件夹配置

#### 配置1：训练单个子文件夹（推荐）

```yaml
# 在配置文件中指定
subfolder: QF75
```

**优点：**
- ✅ 控制训练内容
- ✅ 便于对比不同配置
- ✅ 避免数据混杂

**使用场景：**
- 研究不同JPEG质量的影响
- 对比不同数据集
- 独立训练每个类别

#### 配置2：使用所有子文件夹

```yaml
# 留空或注释掉
subfolder:
```

**优点：**
- ✅ 利用所有数据
- ✅ 模型泛化能力更强

**缺点：**
- ❌ 无法分析单个类别效果
- ❌ 可能混淆不同数据特性

### 文件命名要求

**关键规则：** 各目录下的文件名必须对应

**正确示例：**
```
original/QF75/img_001.jpg    ✅
embedded/QF75/img_001.jpg    ✅
distorted/QF75/img_001.jpg   ✅
masks/QF75/img_001.png       ✅ (扩展名可以不同)
```

**错误示例：**
```
original/QF75/img_001.jpg    ❌
embedded/QF75/image_001.jpg  ❌ (文件名不一致)
```

### 扩展名处理

**✅ 自动处理：** 数据加载器会自动处理扩展名差异

**支持的组合：**
- Original: `.jpg` + Masks: `.png` ✅
- Original: `.jpg` + Masks: `.jpg` ✅
- Original: `.png` + Masks: `.png` ✅

**内部处理：**
```python
# 对于 original/QF75/img_001.jpg
# 自动查找 masks/QF75/img_001.png
img_base = os.path.splitext(img_rel_path)[0]
mask_path = img_base + '.png'
```

### 数据验证

**检查数据一致性：**
```bash
# 统计各目录文件数
echo "Original:"
find data/mask_training_data/original/QF75 -name "*.jpg" | wc -l

echo "Masks:"
find data/mask_training_data/masks/QF75 -name "*.png" | wc -l

# 测试数据加载
python test_dataset.py
```

---

## 📊 TensorBoard使用

### 启动TensorBoard

```bash
# 基础启动
tensorboard --logdir checkpoints/u2net_QF75/*/tb_logs --port 6006

# 指定具体实验
tensorboard --logdir checkpoints/u2net_QF75/2025_11_24T23_06_06/tb_logs --port 6006

# 对比多个实验
tensorboard --logdir checkpoints/ --port 6006
```

**访问：** 打开浏览器访问 `http://localhost:6006`

### 可视化指标

#### SCALARS（标量）

**Loss（损失）：**
- `mask_loss` - MSE损失
- **目标：** 持续下降，收敛到<0.05

**Accuracy（准确率）：**
- `mask_pred_acc` - 像素级准确率
- **目标：** 持续上升，达到>0.95

**Mask Statistics：**
- `mask_percentage` - mask区域占比
- **作用：** 监控数据平衡性
- **正常范围：** 0.1-0.5

**Training Info：**
- `learning_rate` - 当前学习率
- **观察：** 学习率调度是否正常
- `training_stage` - 当前训练阶段（1/2/3）

### 常用功能

#### 1. 平滑曲线

左侧调整 `Smoothing` 滑块：
- 0.0：原始数据
- 0.6：轻微平滑（推荐）
- 0.9：高度平滑

#### 2. 对比实验

**同时可视化多个实验：**
```bash
tensorboard --logdir_spec=\
exp1:checkpoints/exp1/*/tb_logs,\
exp2:checkpoints/exp2/*/tb_logs
```

#### 3. 实时更新

TensorBoard会自动刷新，显示最新的训练数据。

#### 4. 下载数据

点击曲线左下角的下载按钮，导出CSV数据进行分析。

### TensorBoard配置优化

**减少磁盘占用：**
```yaml
tb_log_interval: 50    # 减少记录频率（从10增加到50）
```

**权衡：**
- 更小的间隔：曲线更平滑，磁盘占用更大
- 更大的间隔：磁盘占用小，曲线可能有跳跃

**推荐配置：**
- 快速实验：`tb_log_interval: 20`
- 正式训练：`tb_log_interval: 10`
- 长期训练：`tb_log_interval: 50`

### 关闭TensorBoard

如果不需要可视化：
```yaml
use_tensorboard: false
```

**优点：**
- 节省磁盘空间
- 略微加快训练速度

---

## 🔧 高级配置

### 多GPU训练

**当前版本：** 单GPU训练

**如需多GPU：** 需要修改代码使用`Accelerator`的分布式功能

```python
# 在train_u2net.py中
accelerator = Accelerator()
model = accelerator.prepare(model)
```

### 数据增强

**当前版本：** 无数据增强

**如需添加：** 修改`utils/mask_loader.py`

```python
from torchvision import transforms

self.transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.RandomHorizontalFlip(p=0.5),  # 新增
    transforms.RandomRotation(10),            # 新增
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
])
```

### 混合精度训练

**当前版本：** FP32训练

**如需FP16：** 修改代码启用`Accelerator`的混合精度

```python
accelerator = Accelerator(mixed_precision='fp16')
```

**优点：**
- 2x加速
- 减少显存占用

**缺点：**
- 可能影响精度
- 需要调整学习率

### 学习率预热

**当前实现：** 已包含2%步数的warmup

```python
# 在U2Net_Network.py中
num_warmup_steps=int(num_training_steps * 0.02)
```

**修改warmup比例：**
```python
# 改为5%
num_warmup_steps=int(num_training_steps * 0.05)
```

### 梯度累积

**如需模拟大batch_size但显存不足：**

修改训练循环，每N步更新一次：
```python
accumulation_steps = 4
for i, (fused, mask) in enumerate(dataloader):
    loss = train_step(fused, mask)
    loss = loss / accumulation_steps
    loss.backward()
    
    if (i + 1) % accumulation_steps == 0:
        optimizer.step()
        optimizer.zero_grad()
```

等效于 `batch_size = 16 × 4 = 64`

---

## 📋 配置模板

### 快速实验
```yaml
device: "cuda:0"
num_training_steps: 10000
batch_size: 16
lr: 0.0001
subfolder: QF75
stage1_steps: 10000
stage2_steps: 10000
use_tensorboard: true
tb_log_interval: 20
```

### 标准训练
```yaml
device: "cuda:0"
num_training_steps: 100000
batch_size: 16
lr: 0.0001
subfolder: QF75
stage1_steps: 500
stage2_steps: 1000
use_tensorboard: true
tb_log_interval: 10
save_best_model: true
```

### 大规模训练
```yaml
device: "cuda:0"
num_training_steps: 200000
batch_size: 32
lr: 0.0001
subfolder:              # 使用所有子文件夹
stage1_steps: 1000
stage2_steps: 2000
use_tensorboard: true
tb_log_interval: 10
save_best_model: true
```

---

## 📚 更多资源

- **训练指南：** `TRAINING_GUIDE.md` - 完整训练流程
- **验证指南：** `VALIDATION_GUIDE.md` - 模型验证方法
- **模型指南：** `MODEL_GUIDE.md` - 模型选择建议
- **快速参考：** `QUICK_REFERENCE.md` - 常用命令

---

**版本：** v1.0（合并版） | **更新：** 2025-11-25 | **作者：** MaskWM Team

