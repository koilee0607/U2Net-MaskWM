# ✅ U2-Net 验证完整指南

**一站式验证指南** - 从快速验证到深度分析的完整流程

---

## 📋 目录

1. [快速开始](#快速开始)
2. [验证 vs 推理](#验证-vs-推理)
3. [完整功能](#完整功能)
4. [样本可视化](#样本可视化)
5. [高级用法](#高级用法)
6. [常见问题](#常见问题)

---

## 🚀 快速开始

### 基础验证（200张图片）

```bash
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    --max_samples 200 \
    --device cuda:0
```

**输出：**
```
成功验证: 200 / 200 张图片

📊 平均指标:
  Accuracy:  0.9612 ± 0.0413  (像素级准确率)
  IoU:       0.9006 ± 0.1309  (交并比)
  Precision: 0.9449 ± 0.1078  (精确率)
  Recall:    0.9390 ± 0.1220  (召回率)
  F1 Score:  0.9400 ± 0.1154  (综合指标)
```

### 验证 + 可视化样本

```bash
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    --max_samples 200 \
    --save_samples \
    --num_save_samples 20 \
    --device cuda:0
```

**输出目录：**
```
results/validation_u2net_best_acc_20251125_134522/
├── validation_results.txt       # 详细统计报告
├── sample_1/                   # 前20张样本可视化
│   ├── fused.png
│   ├── mask_gt.png
│   ├── mask_pred.png
│   └── mask_pred_binary.png
├── sample_2/
└── ...
```

### 查看可视化结果

```bash
# 网格查看20个样本
python view_samples.py grid results/validation_* -n 20

# 查看单个样本
python view_samples.py single results/validation_*/sample_1

# 保存对比图
python view_samples.py grid results/validation_* -n 20 -o comparison.png
```

---

## 🔍 验证 vs 推理

### validate_u2net.py（批量验证）

**用途：** 📊 全面评估模型性能

**特点：**
- 处理成千上万张图片
- 5种评估指标 + 统计
- 自动处理子文件夹
- 容错继续（不因单张失败而中断）
- 进度条显示

**使用场景：**
- 训练后评估
- 模型对比
- 论文/报告数据
- 超参数调优

**评估指标：**
| 指标 | 说明 | 目标值 |
|------|------|--------|
| Accuracy | 像素级准确率 | >95% |
| IoU | 区域重叠度 | >90% |
| Precision | 预测精确度 | >95% |
| Recall | 目标召回率 | >95% |
| F1 Score | 综合指标 | >95% |

### inference_u2net.py（单张推理）

**用途：** 🔍 快速测试/调试

**特点：**
- 处理单张图片
- 2种基础指标（IoU, Accuracy）
- 保存可视化结果

**使用场景：**
- 快速测试
- 调试特定样本
- 演示效果

**对比：**
```
validate_u2net.py = 望远镜（看全局）
inference_u2net.py = 显微镜（看细节）
```

**推荐工作流：**
```
1. 训练后 → inference_u2net.py 快速测试单张
2. 确认正常 → validate_u2net.py 批量评估（100张）
3. 如果满意 → validate_u2net.py 完整验证（全部）
4. 发现问题 → inference_u2net.py 分析特定样本
```

---

## ⚙️ 完整功能

### 所有参数说明

#### 必需参数
```bash
--model_path PATH          # 模型权重路径
```

#### 数据参数
```bash
--data_root PATH           # 验证数据根目录（默认：data/mask_val_data）
--subfolder NAME           # 子文件夹名称（如QF75）
--processed_type TYPE      # 使用的图片类型：original/embedded/distorted
```

#### 设备参数
```bash
--device DEVICE            # 计算设备（默认：cuda:0）
```

#### 验证参数
```bash
--max_samples N            # 最大验证样本数（用于快速测试）
```

#### 输出参数
```bash
--output_dir PATH          # 输出目录（默认自动添加时间戳）
--model_name NAME          # 模型名称标识（用于目录命名）
--no_timestamp             # 不添加时间戳（使用固定目录）
--save_results             # 保存详细结果（默认True）
--save_per_image           # 保存每张图片的详细指标
--save_samples             # 保存样本图片
--num_save_samples N       # 保存样本数量（默认10）
```

### 输出目录命名规则

**默认（自动）：**
```bash
python validate_u2net.py --model_path u2net_best_acc.pth
# 输出：results/validation_u2net_best_acc_20251125_134522/
```

**自定义模型名：**
```bash
python validate_u2net.py \
    --model_path u2net.pth \
    --model_name QF75_exp1
# 输出：results/validation_QF75_exp1_20251125_134522/
```

**固定目录名：**
```bash
python validate_u2net.py \
    --model_path u2net.pth \
    --no_timestamp \
    --output_dir results/latest
# 输出：results/latest/ （会覆盖）
```

### 评估指标详解

#### Accuracy（准确率）
- **定义：** 正确预测的像素占总像素的比例
- **计算：** `(预测正确的像素数) / (总像素数)`
- **优点：** 直观易懂
- **缺点：** mask区域很小时可能不敏感

#### IoU（交并比）
- **定义：** 预测区域与真实区域的重叠度
- **计算：** `(交集) / (并集)`
- **优点：** 更关注目标区域
- **范围：** 0~1，越高越好

#### Precision（精确率）
- **定义：** 预测为正的样本中真正例的比例
- **计算：** `(真正例) / (预测为正)`
- **意义：** 高precision = 较少误报

#### Recall（召回率）
- **定义：** 真正例中被预测出来的比例
- **计算：** `(真正例) / (实际正例)`
- **意义：** 高recall = 较少漏报

#### F1 Score
- **定义：** Precision和Recall的调和平均
- **计算：** `2 × (P × R) / (P + R)`
- **意义：** 平衡precision和recall

---

## 🎨 样本可视化

### 保存样本

#### 基础用法
```bash
# 保存前10张（默认）
python validate_u2net.py \
    --model_path model.pth \
    --save_samples

# 保存前20张
python validate_u2net.py \
    --model_path model.pth \
    --save_samples \
    --num_save_samples 20

# 只验证100张，全部保存
python validate_u2net.py \
    --model_path model.pth \
    --max_samples 100 \
    --save_samples \
    --num_save_samples 100
```

#### 样本内容

每个样本包含4张图片：

| 文件 | 内容 | 用途 |
|------|------|------|
| `fused.png` | 输入图像 | 模型实际看到的 |
| `mask_gt.png` | 真实mask | 正确答案 |
| `mask_pred.png` | 预测mask（灰度） | 原始预测值 |
| `mask_pred_binary.png` | 预测mask（二值） | 二值化结果 |

### 查看样本

#### 使用view_samples.py（推荐）

**查看单个样本：**
```bash
python view_samples.py single results/validation_*/sample_1
```

**网格查看多个：**
```bash
# 查看前5个
python view_samples.py grid results/validation_* -n 5

# 查看前20个
python view_samples.py grid results/validation_* -n 20
```

**对比不同模型：**
```bash
python view_samples.py compare \
    results/validation_best_acc_* \
    results/validation_best_loss_* \
    -s 1
```

**保存对比图：**
```bash
# 智能保存：仅指定文件名，自动保存到验证目录
python view_samples.py grid results/validation_* -n 20 \
    -o my_samples.png
# → 保存到: results/validation_*/my_samples.png ✨

# 或指定完整路径
python view_samples.py grid results/validation_* -n 20 \
    -o /path/to/output.png
```

**列出所有样本：**
```bash
python view_samples.py list results/validation_*
```

#### 使用图片查看器

```bash
# Linux
eog results/validation_*/sample_1/*.png

# macOS
open results/validation_*/sample_1/*.png
```

### 样本数量建议

| 场景 | 推荐数量 | 磁盘空间 |
|------|---------|---------|
| 快速检查 | 5-10张 | ~20-30 MB |
| 日常验证 | 10-20张 | ~30-60 MB |
| 详细分析 | 50-100张 | ~150-300 MB |
| 论文/报告 | 100+张 | ~300+ MB |

---

## 🎯 高级用法

### 场景1：对比不同模型

```bash
# 验证Best Accuracy模型
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --model_name best_acc \
    --save_samples --num_save_samples 20

# 验证Best Loss模型
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_loss.pth \
    --model_name best_loss \
    --save_samples --num_save_samples 20

# 对比结果
grep "Accuracy:" results/validation_*/validation_results.txt

# 可视化对比
python view_samples.py compare \
    results/validation_best_acc_* \
    results/validation_best_loss_* \
    -s 1 -o model_comparison.png
```

### 场景2：跟踪训练进度

```bash
# 验证不同checkpoint
for step in 10000 50000 100000; do
    python validate_u2net.py \
        --model_path checkpoints/.../u2net_${step}.pth \
        --model_name step_${step} \
        --max_samples 500
done

# 查看进度
grep "Accuracy:" results/validation_step_*/validation_results.txt
```

### 场景3：完整验证（后台运行）

```bash
nohup python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --save_samples \
    --num_save_samples 50 \
    > validation.log 2>&1 &

# 监控进度
tail -f validation.log

# 查看后台任务
jobs
```

### 场景4：不同数据集验证

```bash
# QF75验证
python validate_u2net.py \
    --model_path model.pth \
    --subfolder QF75 \
    --model_name QF75_val

# QF90验证
python validate_u2net.py \
    --model_path model.pth \
    --subfolder QF90 \
    --model_name QF90_val

# 对比不同QF的性能
grep "Accuracy:" results/validation_QF*/validation_results.txt
```

---

## ❓ 常见问题

### Q1: CUDA out of memory

**解决方案：**
```bash
# 使用CPU（会慢很多）
python validate_u2net.py ... --device cpu

# 或分批验证
python validate_u2net.py ... --max_samples 1000
```

### Q2: FileNotFoundError

**检查步骤：**
```bash
# 1. 检查模型路径
ls checkpoints/.../models/*.pth

# 2. 检查数据路径
ls data/mask_val_data/original/QF75/ | wc -l

# 3. 确认子文件夹名称（Linux区分大小写！）
ls data/mask_val_data/original/
```

### Q3: 验证速度慢

**优化方法：**
1. 先用少量样本测试：`--max_samples 100`
2. 使用更快的GPU：`--device cuda:0`
3. 减少保存的样本数
4. 不保存样本：移除`--save_samples`

### Q4: 指标偏低

**可能原因：**
1. **过拟合** → 训练集好但验证集差
2. **数据分布不同** → 检查train和val数据
3. **模型未收敛** → 尝试更晚的checkpoint
4. **配置错误** → 确认`--processed_type`和`--subfolder`

### Q5: 如何找到最新结果

```bash
# 查看最新的验证报告
cat $(ls -t results/validation_*/validation_results.txt | head -1)

# 列出所有结果目录
ls -lt results/validation_*/

# 对比所有结果
for dir in results/validation_*/; do
    echo "$(basename $dir):"
    grep "Accuracy:" "$dir/validation_results.txt"
done
```

### Q6: 清理旧结果

```bash
# 只保留最近10个
ls -t results/validation_* -d | tail -n +11 | xargs rm -rf

# 删除超过7天的结果
find results/ -name "validation_*" -type d -mtime +7 -exec rm -rf {} +
```

---

## 📊 完整验证流程（推荐）

```bash
# 步骤1: 快速测试（100张）
echo "🔍 步骤1: 快速测试"
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    --max_samples 100 \
    --device cuda:0

# 步骤2: 如果结果正常（Accuracy > 95%），完整验证
echo "✅ 步骤2: 完整验证"
python validate_u2net.py \
    --model_path checkpoints/.../u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --subfolder QF75 \
    --save_samples \
    --num_save_samples 20 \
    --device cuda:0

# 步骤3: 查看结果
echo "📊 步骤3: 查看结果"
cat results/validation_*/validation_results.txt

# 步骤4: 查看样本
echo "🎨 步骤4: 可视化样本"
python view_samples.py grid results/validation_* -n 20
```

---

## 📚 更多资源

- **训练指南：** `TRAINING_GUIDE.md` - 完整的训练流程
- **配置指南：** `CONFIGURATION_GUIDE.md` - 详细配置说明
- **模型指南：** `MODEL_GUIDE.md` - 模型选择建议
- **快速参考：** `QUICK_REFERENCE.md` - 常用命令速查

---

**版本：** v2.0（合并版） | **更新：** 2025-11-25 | **作者：** MaskWM Team
