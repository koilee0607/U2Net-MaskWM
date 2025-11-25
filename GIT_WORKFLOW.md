# Git 实验管理工作流

本文档介绍如何使用Git分支管理模型实验。

## 🎯 基本概念

- **main分支**: 稳定的baseline版本（当前已保存）
- **实验分支**: 用于尝试新想法的分支
- **提交(commit)**: 保存代码快照
- **合并(merge)**: 将成功的实验合并回main

---

## 🚀 快速开始实验

### 1. 创建实验分支

```bash
# 从main分支创建新的实验分支
git checkout -b experiment-v1
```

现在您在`experiment-v1`分支，可以随意修改代码！

### 2. 修改代码

```bash
# 例如：修改U2Net模型结构
vim models/U2Net_Network.py

# 或修改训练配置
vim configs/train/train_u2net.yaml
```

### 3. 保存修改

```bash
# 查看修改了哪些文件
git status

# 提交修改
git add .
git commit -m "exp: Add attention module to U2Net"
```

### 4. 训练实验版本

```bash
# 使用新代码训练
python train_u2net.py --model_name u2net_exp_v1

# 验证
python validate_u2net.py --model_path checkpoints/.../u2net_best_acc.pth
```

### 5. 根据结果决定

**如果实验成功** ✅
```bash
# 切回main分支
git checkout main

# 合并实验分支
git merge experiment-v1

# 推送到GitHub
git push
```

**如果实验失败** ❌
```bash
# 切回main分支（放弃实验）
git checkout main

# 可选：保留实验分支供以后参考
# 不需要任何操作，分支会保留

# 或删除实验分支
git branch -D experiment-v1
```

**继续改进实验** 🔄
```bash
# 留在实验分支继续修改
# 修改代码...
git add .
git commit -m "exp: Improve attention implementation"
```

---

## 📋 常用命令

### 查看状态

```bash
# 查看当前分支
git branch

# 查看修改的文件
git status

# 查看提交历史
git log --oneline

# 查看两个分支的差异
git diff main experiment-v1
```

### 切换分支

```bash
# 切换到main分支
git checkout main

# 切换到实验分支
git checkout experiment-v1

# 创建并切换到新分支
git checkout -b experiment-v2
```

### 保存修改

```bash
# 添加所有修改的文件
git add .

# 添加特定文件
git add models/U2Net_Network.py

# 提交
git commit -m "描述您的修改"
```

### 对比差异

```bash
# 对比当前文件与上次提交的差异
git diff

# 对比两个分支的差异
git diff main experiment-v1

# 对比特定文件
git diff main experiment-v1 -- models/U2Net_Network.py
```

---

## 🎨 实验管理策略

### 方法1：多个并行实验

```bash
# 实验1：更深的网络
git checkout -b exp-deeper-network
# 修改代码...
git commit -m "exp: Add 2 more layers"
python train_u2net.py --model_name u2net_deeper

# 切回main，开始实验2
git checkout main
git checkout -b exp-attention
# 修改代码...
git commit -m "exp: Add attention mechanism"
python train_u2net.py --model_name u2net_attention

# 对比两个实验
# 查看exp-deeper-network的验证结果
# 查看exp-attention的验证结果
# 选择最好的一个合并到main
```

### 方法2：渐进式改进

```bash
# 创建实验分支
git checkout -b exp-improvements

# 第一次改进
# 修改...
git commit -m "exp: Step 1 - Add dropout"
python train_u2net.py --model_name u2net_exp_step1

# 第二次改进
# 修改...
git commit -m "exp: Step 2 - Increase batch size"
python train_u2net.py --model_name u2net_exp_step2

# 第三次改进
# 修改...
git commit -m "exp: Step 3 - Adjust learning rate"
python train_u2net.py --model_name u2net_exp_step3

# 如果所有改进都有效，合并到main
git checkout main
git merge exp-improvements
```

---

## 💡 最佳实践

### 1. 提交信息规范

使用清晰的前缀：

```bash
git commit -m "feat: 新功能"
git commit -m "exp: 实验性修改"
git commit -m "fix: 修复bug"
git commit -m "docs: 更新文档"
git commit -m "refactor: 重构代码"
git commit -m "perf: 性能优化"
```

### 2. 频繁提交

```bash
# 好习惯：每个小改动就提交
git commit -m "exp: Add attention layer"
git commit -m "exp: Adjust attention parameters"
git commit -m "exp: Fix attention dimension mismatch"

# 而不是改了很多才提交一次
git commit -m "exp: Various changes"  # ❌ 不好
```

### 3. 实验记录

在每个实验分支创建一个记录文件：

```bash
# 在实验分支
git checkout -b exp-attention

# 创建实验记录
cat > EXPERIMENT_NOTES.md << 'EOF'
# Experiment: Attention Mechanism

## 目标
在U2Net中添加注意力机制，提高mask预测精度

## 修改内容
- models/U2Net_Network.py: 添加AttentionBlock
- 在encoder和decoder之间插入attention

## 预期结果
- 提高IoU > 0.95
- 保持训练速度

## 实际结果
[待填写]
EOF

git add EXPERIMENT_NOTES.md
git commit -m "docs: Add experiment notes"
```

### 4. 标记重要版本

```bash
# 标记baseline版本
git tag -a v1.0-baseline -m "Initial baseline, 98.17% acc"

# 标记最佳实验
git tag -a v1.1-attention -m "Best model with attention, 99.2% acc"

# 查看所有标记
git tag -l

# 推送标记到GitHub
git push --tags
```

---

## 🔧 故障排除

### 切换分支时有未提交的修改

```bash
# 方法1：先提交
git add .
git commit -m "WIP: work in progress"
git checkout main

# 方法2：暂存修改
git stash
git checkout main
# 稍后恢复
git checkout experiment-v1
git stash pop
```

### 意外修改了main分支

```bash
# 撤销未提交的修改
git checkout -- .

# 撤销最后一次提交（但保留修改）
git reset --soft HEAD~1

# 完全撤销最后一次提交（丢弃修改）⚠️
git reset --hard HEAD~1
```

### 查看某个历史版本

```bash
# 查看提交历史
git log --oneline

# 临时切换到某个历史版本
git checkout <commit-id>

# 返回最新版本
git checkout main
```

---

## 🎯 推荐工作流

### 日常实验流程

```bash
# 1. 确保在main分支
git checkout main

# 2. 创建实验分支
git checkout -b exp-$(date +%Y%m%d)-your-idea

# 3. 修改代码
vim models/U2Net_Network.py

# 4. 提交修改
git add .
git commit -m "exp: Describe your changes"

# 5. 训练
python train_u2net.py --model_name u2net_exp_$(date +%Y%m%d)

# 6. 验证
python validate_u2net.py --model_path checkpoints/.../u2net_best_acc.pth

# 7. 决定
# 成功 → git checkout main && git merge exp-xxx
# 失败 → git checkout main （放弃）
# 继续 → 留在分支继续改进
```

---

## 📚 扩展阅读

### GitHub操作

```bash
# 推送到GitHub（连接后）
git push

# 拉取最新代码（如果在多台机器工作）
git pull

# 推送所有分支
git push --all

# 推送标签
git push --tags
```

### 配合配置文件

```bash
# 实验分支：修改配置而不是代码
git checkout -b exp-hyperparams

# 复制配置文件
cp configs/train/train_u2net.yaml configs/train/train_u2net_exp.yaml

# 修改新配置
vim configs/train/train_u2net_exp.yaml

# 提交
git add configs/train/train_u2net_exp.yaml
git commit -m "exp: Test larger batch size"

# 使用新配置训练
python train_u2net.py --config configs/train/train_u2net_exp.yaml
```

---

## 🎉 总结

使用Git管理实验的优势：

✅ **安全**: baseline永远保留，实验失败不影响主代码  
✅ **清晰**: 每个实验在独立分支，互不干扰  
✅ **可追溯**: 完整的修改历史，随时回到任意版本  
✅ **高效**: 快速切换版本，无需手动备份代码  
✅ **协作**: 配合GitHub，团队成员可同时做实验  

**记住**: 
1. **main分支** = 稳定版本（不在此修改）
2. **实验分支** = 随意修改（失败了就放弃）
3. **频繁提交** = 更细粒度的版本控制

---

## 💬 快速参考卡

```bash
# 创建实验
git checkout -b exp-name

# 查看状态
git status
git branch

# 保存修改
git add .
git commit -m "message"

# 切换分支
git checkout main           # 回到baseline
git checkout exp-name       # 回到实验

# 合并实验
git checkout main
git merge exp-name

# 推送GitHub
git push
```

---

**准备好开始您的第一个实验了吗？** 🚀

```bash
git checkout -b my-first-experiment
# 开始修改代码吧！
```

