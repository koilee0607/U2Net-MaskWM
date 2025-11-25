# 更新日志

## v2.0 (2025-11-25)

### 📚 文档重组
- 从19个文档精简到7个核心文档（减少58%）
- 消除重复内容，统一命名规范
- 创建：`TRAINING_GUIDE.md`, `VALIDATION_GUIDE.md`, `CONFIGURATION_GUIDE.md`, `QUICK_REFERENCE.md`
- 归档旧版本文档到 `docs/archive/`

### ✨ 功能改进
- **view_samples.py**: 智能输出路径
  - 使用 `-o filename.png` 时自动保存到对应的验证目录
  - 支持相对/绝对路径的灵活配置
  - 示例：`python view_samples.py grid results/validation_xxx -n 5 -o samples.png`
    → 自动保存到 `results/validation_xxx/samples.png`

---

## v1.3 (2025-11-24)

### 💎 新增最优模型自动保存

**智能追踪并保存训练过程中的最优模型**

- **修改文件**：
  - `train_u2net.py`：添加最优模型追踪和保存逻辑
  - `configs/train/train_u2net.yaml`：添加最优模型保存配置
  - 文档已同步更新

- **新增特性**：
  - 🏆 **三种最优模型**：
    - `u2net_best_acc.pth` - 准确率最高的模型（推荐推理使用）
    - `u2net_best_loss.pth` - 损失最低的模型（供训练分析）
    - `u2net_latest.pth` - 最新模型（用于断点续训）
  
  - 📊 **实时追踪**：
    - 每100步检查一次是否为最优（可配置）
    - 发现更优模型时自动保存并提示
    - TensorBoard记录历史最优指标（Best/accuracy, Best/loss）
  
  - 📝 **训练总结**：
    - 训练结束输出最优指标汇总
    - 记录最优模型对应的训练步数
    - 日志文件自动保存最优指标

- **配置参数**：
  ```yaml
  save_best_model: true           # 是否启用（默认开启）
  best_model_check_interval: 100  # 检查间隔
  save_latest_interval: 1000      # latest更新频率
  ```

- **使用示例**：
  ```bash
  # 训练过程中会看到：
  ✨ New best accuracy model saved! Acc: 0.965432 at step 2300
  ✨ New best loss model saved! Loss: 0.012345 at step 2500
  💾 Latest model updated at step 3000
  
  # 训练结束后：
  ============================================================
  Training Completed!
  ============================================================
  Final model: checkpoints/u2net_mask/xxx/models/u2net_100000.pth
  
  📊 Best Models Summary:
    ✅ Best Accuracy: 0.976543 (at step 87600)
       Saved as: checkpoints/u2net_mask/xxx/models/u2net_best_acc.pth
    ✅ Best Loss: 0.008234 (at step 89200)
       Saved as: checkpoints/u2net_mask/xxx/models/u2net_best_loss.pth
    ✅ Latest Model: checkpoints/u2net_mask/xxx/models/u2net_latest.pth
  ============================================================
  ```

- **推荐用法**：
  - 🎯 **生产推理**：使用 `u2net_best_acc.pth`（最高准确率保证质量）
  - 🔬 **研究分析**：对比 `best_acc` vs `best_loss`，理解训练动态
  - 🔄 **断点续训**：从 `u2net_latest.pth` 恢复训练（待实现加载功能）

- **技术亮点**：
  - ✅ 低开销：仅定期检查，不影响训练速度
  - ✅ 智能化：自动识别并保存最优模型
  - ✅ 可配置：灵活控制检查频率
  - ✅ 可观测：TensorBoard实时显示最优指标历史

---

## v1.2 (2025-11-24)

### ✨ 新增TensorBoard支持

**增强日志记录，实时可视化训练过程**

- **修改文件**：
  - `train_u2net.py`：集成TensorBoard SummaryWriter
  - `configs/train/train_u2net.yaml`：添加TensorBoard配置选项
  - 文档已同步更新

- **新增特性**：
  - 📊 **实时可视化**：通过TensorBoard Web界面实时查看训练指标
  - 📈 **多维度记录**：
    - Loss/mask_loss - 掩码预测损失
    - Metrics/mask_pred_acc - 掩码预测准确率
    - Metrics/mask_percentage - 掩码覆盖率
    - Training/learning_rate - 学习率变化
    - Training/stage - 当前训练阶段（1/2/3）
  - 📝 **事件标记**：阶段切换时自动记录文本事件
  - ⚙️ **灵活配置**：可通过配置文件开关TensorBoard和调整记录频率

- **配置参数**：
  ```yaml
  use_tensorboard: true  # 是否启用TensorBoard
  tb_log_interval: 10    # 记录间隔（每N步）
  ```

- **使用方法**：
  ```bash
  # 1. 启动训练（会自动创建TensorBoard日志）
  python train_u2net.py --model_name u2net_mask
  
  # 2. 在另一个终端启动TensorBoard
  tensorboard --logdir=checkpoints/u2net_mask
  
  # 3. 浏览器访问 http://localhost:6006
  ```

- **优势**：
  - ✅ 实时监控：训练过程中随时查看指标变化
  - ✅ 曲线对比：多次训练结果可视化对比
  - ✅ 问题诊断：快速发现过拟合、欠拟合等问题
  - ✅ 零成本：PyTorch自带，无需额外配置

---

## v1.1 (2025-11-24)

### 🎯 优化改进

**将stage切换步数移到配置文件**

- **修改文件**：
  - `train_u2net.py`：从配置文件读取`stage1_steps`和`stage2_steps`
  - `configs/train/train_u2net.yaml`：明确标注阶段切换参数的作用
  - 文档已同步更新

- **新增特性**：
  - 训练开始时显示阶段配置信息
  - 日志文件自动记录阶段切换配置
  - 支持默认值（stage1: 500, stage2: 1000）
  - 阶段切换时打印具体步数

- **代码变更**：
  ```python
  # 之前：硬编码
  if num == 501:
      dataset.set_stage('stage2')
  elif num == 1001:
      dataset.set_stage('stage3')
  
  # 现在：配置化
  stage1_end = config.get('stage1_steps', 500)
  stage2_end = config.get('stage2_steps', 1000)
  
  if num == stage1_end + 1:
      dataset.set_stage('stage2')
  elif num == stage2_end + 1:
      dataset.set_stage('stage3')
  ```

- **优势**：
  - ✅ 更灵活：可以通过修改配置文件调整训练策略
  - ✅ 更清晰：训练开始时显示完整的阶段配置
  - ✅ 更易用：无需修改代码即可调整切换点
  - ✅ 更健壮：提供默认值，向后兼容

### 📝 配置文件示例

```yaml
# configs/train/train_u2net.yaml
device: cuda:0
num_training_steps: 100000
num_save_steps: 10000
dataset_path: data/mask_training_data
batch_size: 16
lr: 0.0001
use_scheduler: cosine
image_size: 256

# 三阶段训练策略切换点
stage1_steps: 500      # Stage1结束步数：0-500使用原始图
stage2_steps: 1000     # Stage2结束步数：501-1000使用嵌入图，1001+使用失真图
```

### 🔧 使用方法

训练时只需修改配置文件即可调整阶段切换点，例如：

```yaml
# 延长Stage1，缩短Stage2
stage1_steps: 800      # 0-800使用原始图
stage2_steps: 1200     # 801-1200使用嵌入图，1201+使用失真图
```

---

## v1.0 (2025-01-23)

### 🎉 初始版本

- 完整实现U2-Net独立训练系统
- 从MaskWM中提取并独立U2-Net掩码预测网络
- 实现三阶段渐进式训练策略
- 完整的训练和推理脚本
- 详细的项目文档

