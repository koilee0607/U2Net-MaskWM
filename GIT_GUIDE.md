# Git + GitHub 完整使用指南

本文档介绍如何使用Git和GitHub管理U2Net项目的版本和实验。

## 📖 目录

- [快速开始](#快速开始)
- [GitHub连接设置](#github连接设置)
- [实验管理工作流](#实验管理工作流)
- [常用命令](#常用命令)
- [最佳实践](#最佳实践)
- [故障排除](#故障排除)
- [快速参考](#快速参考)

---

## 🚀 快速开始

如果您已经完成GitHub连接，可以立即开始实验：

### 1. 为baseline打标签（推荐）

```bash
# 标记当前版本为baseline
git tag -a v1.0-baseline -m "Initial baseline version"
git push --tags
```

### 2. 创建实验分支

```bash
# 创建并切换到实验分支
git checkout -b experiment-v1
```

### 3. 开始实验

```bash
# 修改代码
vim models/U2Net_Network.py

# 提交修改
git add .
git commit -m "exp: Your changes"

# 推送到GitHub
git push -u origin experiment-v1

# 训练
python train_u2net.py --model_name u2net_exp_v1
```

### 4. 根据结果决定

- **成功** → 合并到main: `git checkout main && git merge experiment-v1 && git push`
- **失败** → 切回baseline: `git checkout main`
- **继续** → 留在分支改进

---

## 🔧 GitHub连接设置

如果还未连接到GitHub，请先完成以下设置。

### 方式1：SSH密钥（推荐）⭐

**优点**：无需token，更安全，一次配置永久使用

#### 步骤1：检查或生成SSH密钥

```bash
# 检查是否已有SSH密钥
ls -la ~/.ssh/id_*.pub

# 如果没有，生成新密钥
ssh-keygen -t ed25519 -C "your_email@example.com"
```

#### 步骤2：添加SSH公钥到GitHub

```bash
# 查看公钥
cat ~/.ssh/id_rsa.pub
# 或
cat ~/.ssh/id_ed25519.pub
```

复制输出的公钥，然后：
1. 访问：https://github.com/settings/keys
2. 点击："New SSH key"
3. Title: U2Net-MaskWM
4. Key: 粘贴公钥（整行）
5. 点击："Add SSH key"

#### 步骤3：配置远程仓库

```bash
# 如果是新仓库
git remote add origin git@github.com:您的用户名/仓库名.git

# 如果需要切换到SSH
git remote set-url origin git@github.com:您的用户名/仓库名.git

# 测试连接
ssh -T git@github.com
# 看到 "Hi username! You've successfully authenticated" 表示成功

# 推送代码
git push -u origin main
```

---

### 方式2：Personal Access Token

**适合**：无法使用SSH的环境（某些公司网络）

#### 步骤1：创建Token

1. 访问：https://github.com/settings/tokens
2. 点击："Generate new token" → "Generate new token (classic)"
3. 配置：
   - **Note**: U2Net-MaskWM Token
   - **Expiration**: 90 days（或更长）
   - **Scopes**: 勾选 ☑ `repo`（完整仓库访问）
4. 点击："Generate token"
5. **立即复制token**（格式：`ghp_xxxxxx...`）

⚠️ 离开页面后无法再查看token！

#### 步骤2：配置credential helper

```bash
# 让Git记住token，只需输入一次
git config --global credential.helper store
```

#### 步骤3：推送代码

```bash
git push -u origin main
```

系统会提示输入：
- Username: 您的GitHub用户名
- Password: 粘贴您的token（不是GitHub密码）

---

## 🎯 实验管理工作流

### 基本概念

- **main分支**: 稳定的baseline版本（已保存）
- **实验分支**: 用于尝试新想法的分支
- **标签(tag)**: 标记重要版本的里程碑
- **提交(commit)**: 保存代码快照
- **合并(merge)**: 将成功的实验合并回main

### 完整实验流程

```bash
# 1. 确保在main分支，创建实验分支
git checkout main
git checkout -b experiment-attention

# 2. 修改代码
vim models/U2Net_Network.py
vim configs/train/train_u2net.yaml

# 3. 查看和提交修改
git status              # 查看修改了什么
git diff                # 查看具体改动
git add .               # 添加所有修改
git commit -m "exp: Add attention mechanism to encoder"

# 4. 推送到GitHub（首次需要-u参数）
git push -u origin experiment-attention

# 5. 训练实验版本
python train_u2net.py --model_name u2net_attention

# 6. 验证效果
python validate_u2net.py \
    --model_path checkpoints/u2net_attention_*/u2net_best_acc.pth \
    --data_root data/mask_val_data \
    --save_samples 20

# 7. 根据结果决定
```

**如果实验成功** ✅
```bash
# 切回main分支
git checkout main

# 合并实验分支
git merge experiment-attention

# 打标签标记新版本
git tag -a v1.1-attention -m "Added attention mechanism, improved accuracy"

# 推送到GitHub
git push
git push --tags
```

**如果实验失败** ❌
```bash
# 切回main分支（放弃实验）
git checkout main

# 可选：保留分支供以后参考或删除
git branch -D experiment-attention  # 删除分支
```

**如果想继续改进** 🔄
```bash
# 留在实验分支继续修改
git add .
git commit -m "exp: Improve attention implementation"
git push
```

---

## 🎨 实验管理策略

### 策略1：多个并行实验

适合对比不同方案：

```bash
# 实验1：更深的网络
git checkout -b exp-deeper-network
# 修改代码...
git commit -am "exp: Add 2 more layers"
python train_u2net.py --model_name u2net_deeper

# 切回main，开始实验2
git checkout main
git checkout -b exp-attention
# 修改代码...
git commit -am "exp: Add attention mechanism"
python train_u2net.py --model_name u2net_attention

# 对比结果，选择最好的合并到main
```

### 策略2：渐进式改进

适合逐步优化：

```bash
# 创建实验分支
git checkout -b exp-improvements

# 第一次改进
# 修改...
git commit -m "exp: Step 1 - Add dropout"
python train_u2net.py --model_name u2net_step1

# 第二次改进（在同一分支继续）
# 修改...
git commit -m "exp: Step 2 - Increase batch size"
python train_u2net.py --model_name u2net_step2

# 第三次改进
# 修改...
git commit -m "exp: Step 3 - Adjust learning rate"
python train_u2net.py --model_name u2net_step3

# 如果所有改进都有效，合并到main
git checkout main
git merge exp-improvements
```

### 策略3：配置文件实验

适合仅调整超参数：

```bash
# 创建实验分支
git checkout -b exp-hyperparams

# 复制并修改配置文件
cp configs/train/train_u2net.yaml configs/train/train_u2net_exp.yaml
vim configs/train/train_u2net_exp.yaml

# 提交
git add configs/train/train_u2net_exp.yaml
git commit -m "exp: Test larger batch size (32) and lower lr (0.00005)"

# 使用新配置训练
python train_u2net.py \
    --config configs/train/train_u2net_exp.yaml \
    --model_name u2net_exp_hyperparams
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
git log --oneline --graph --all  # 带分支图的历史

# 查看两个分支的差异
git diff main experiment-v1

# 查看远程仓库
git remote -v

# 查看所有标签
git tag -l
```

### 分支操作

```bash
# 创建新分支
git branch experiment-v1

# 切换分支
git checkout main
git checkout experiment-v1

# 创建并切换（常用）
git checkout -b experiment-v2

# 查看所有分支（包括远程）
git branch -a

# 删除本地分支
git branch -d experiment-v1   # 安全删除（已合并）
git branch -D experiment-v1   # 强制删除

# 删除远程分支
git push origin --delete experiment-v1
```

### 提交修改

```bash
# 添加所有修改
git add .

# 添加特定文件
git add models/U2Net_Network.py configs/train/train_u2net.yaml

# 提交
git commit -m "exp: Your message"

# 添加并提交（仅已跟踪文件）
git commit -am "exp: Your message"

# 修改最后一次提交
git commit --amend
```

### 同步GitHub

```bash
# 推送到GitHub
git push

# 首次推送新分支
git push -u origin experiment-v1

# 拉取最新代码
git pull

# 推送所有分支
git push --all

# 推送标签
git push --tags
```

### 合并操作

```bash
# 切换到main分支
git checkout main

# 合并实验分支
git merge experiment-v1

# 如果有冲突，解决后：
git add .
git commit -m "merge: Resolve conflicts"
```

### 标签操作

```bash
# 创建标签
git tag -a v1.0 -m "Initial version"
git tag -a v1.1 -m "Improved version"

# 查看标签
git tag -l
git show v1.0

# 推送标签到GitHub
git push --tags

# 删除标签
git tag -d v1.0              # 删除本地
git push origin --delete v1.0  # 删除远程

# 切换到特定标签
git checkout v1.0
git checkout main  # 返回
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
git commit -m "chore: 杂项（如更新依赖）"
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

### 3. 分支命名规范

```bash
# 好的命名
experiment-attention
experiment-deeper-network
exp-20250125-batch-tuning
fix-data-loader
feature-new-loss

# 不好的命名
test
new
my-branch
abc
```

### 4. 使用标签标记重要版本

```bash
# 标记baseline
git tag -a v1.0-baseline -m "Initial baseline, acc=98.17%"

# 标记最佳模型
git tag -a v1.1-attention -m "Best model with attention, acc=99.2%"

# 标记论文版本
git tag -a v2.0-paper -m "Version used in paper submission"

# 推送标签
git push --tags
```

### 5. 记录实验笔记

在实验分支创建记录文件：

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

## 配置
- batch_size: 16
- learning_rate: 0.0001
- attention_heads: 8

## 预期结果
- 提高IoU > 0.95
- 保持训练速度

## 实际结果
- 训练时间: 3小时
- Best Acc: 99.2%
- Best IoU: 0.96
- 结论: ✅ 成功，准备合并到main
EOF

git add EXPERIMENT_NOTES.md
git commit -m "docs: Add experiment notes"
```

### 6. main分支保护原则

- ✅ **不在main分支直接修改代码**
- ✅ **只通过合并实验分支更新main**
- ✅ **main分支保持稳定可用**
- ✅ **main分支代码总是可以运行的**

---

## 🔧 故障排除

### 切换分支时有未提交的修改

```bash
# 方法1：先提交
git add .
git commit -m "WIP: work in progress"
git checkout main

# 方法2：暂存修改
git stash                # 暂存
git checkout main
git checkout experiment-v1
git stash pop            # 恢复

# 方法3：放弃修改
git checkout -- .        # ⚠️ 会丢失所有未提交的修改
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

### 合并冲突

```bash
# 合并时出现冲突
git merge experiment-v1
# CONFLICT (content): Merge conflict in models/U2Net_Network.py

# 查看冲突文件
git status

# 手动编辑解决冲突
vim models/U2Net_Network.py

# 标记为已解决
git add models/U2Net_Network.py

# 完成合并
git commit -m "merge: Resolve conflicts from experiment-v1"
```

### 撤销已推送的提交

```bash
# 方法1：revert（推荐，保留历史）
git revert HEAD         # 撤销最后一次提交
git push

# 方法2：reset（危险，会改写历史）
git reset --hard HEAD~1
git push --force  # ⚠️ 慎用，可能影响他人
```

### 找回删除的分支

```bash
# 查看所有操作历史
git reflog

# 找到删除前的commit id，重新创建分支
git checkout -b experiment-v1-recovered <commit-id>
```

---

## 🎯 常见问题

### Q: Token忘记保存了怎么办？
**A**: 重新生成一个新token即可，旧token会自动失效。访问 https://github.com/settings/tokens

### Q: 推送报错"Authentication failed"？
**A**: 
1. 检查token是否正确复制（包括开头的`ghp_`）
2. 确保token权限勾选了`repo`
3. 检查token是否过期
4. 如果使用SSH，测试连接: `ssh -T git@github.com`

### Q: 如何回到baseline版本？
**A**:
```bash
# 方法1：切换到main分支
git checkout main

# 方法2：使用标签
git checkout v1.0-baseline

# 方法3：使用commit id
git checkout 91c0484
```

### Q: 如何查看两个版本的差异？
**A**:
```bash
# 对比两个分支
git diff main experiment-v1

# 对比特定文件
git diff main experiment-v1 -- models/U2Net_Network.py

# 查看改动统计
git diff --stat main experiment-v1
```

### Q: 如何在多台机器上工作？
**A**:
```bash
# 机器A：推送
git push

# 机器B：拉取
git pull

# 如果有冲突，先提交本地修改再拉取
git commit -am "Local changes"
git pull
```

### Q: .gitignore不生效？
**A**: 可能是文件已被跟踪
```bash
# 停止跟踪但保留文件
git rm --cached -r data/
git commit -m "chore: Stop tracking data directory"
```

### Q: 如何备份大文件（数据、模型）？
**A**: Git仓库**不适合**存储大文件（已在.gitignore排除）：
- `data/` - 训练数据
- `checkpoints/` - 模型权重
- `results/` - 训练结果

这些需要**单独备份**：
- 使用rsync同步到备份服务器
- 上传到云存储（如AWS S3、阿里云OSS）
- 使用Git LFS（适合100MB内的文件）

---

## 💬 快速参考

### 每日工作流

```bash
# 开始工作
git checkout experiment-v1   # 切换到实验分支
git pull                     # 拉取最新代码（如果多机器）

# 修改代码...
vim models/U2Net_Network.py

# 提交
git add .
git commit -m "exp: Your changes"

# 推送
git push

# 结束工作
git status                   # 确认没有未提交的修改
```

### 快速命令卡

```bash
# === 查看 ===
git status              # 当前状态
git branch              # 所有分支
git log --oneline       # 提交历史

# === 分支 ===
git checkout main       # 切回baseline
git checkout -b exp-v1  # 创建实验分支

# === 提交 ===
git add .
git commit -m "message"
git push

# === 合并 ===
git checkout main
git merge exp-v1
git push

# === 标签 ===
git tag -a v1.0 -m "msg"
git push --tags
```

### SSH vs HTTPS 对比

| 特性 | SSH | HTTPS (Token) |
|------|-----|---------------|
| 安全性 | ⭐⭐⭐⭐⭐ 公钥加密 | ⭐⭐⭐⭐ Token |
| 便利性 | ⭐⭐⭐⭐⭐ 无需密码 | ⭐⭐⭐ 需要token |
| 设置难度 | ⭐⭐⭐ 稍复杂 | ⭐⭐⭐⭐⭐ 简单 |
| 适用场景 | 个人开发，频繁推送 | 临时使用，公司网络限制 |
| 失效时间 | 永久 | Token会过期 |

---

## 🎉 总结

使用Git + GitHub管理实验的优势：

✅ **安全**: baseline永远保留，实验失败不影响主代码  
✅ **清晰**: 每个实验在独立分支，互不干扰  
✅ **可追溯**: 完整的修改历史，随时回到任意版本  
✅ **高效**: 快速切换版本，无需手动备份代码  
✅ **协作**: 配合GitHub，团队成员可同时做实验  
✅ **云备份**: 代码自动备份到GitHub云端

**核心原则**:
1. **main分支** = 稳定版本（不在此直接修改）
2. **实验分支** = 随意修改（失败了就放弃）
3. **频繁提交** = 更细粒度的版本控制
4. **标记版本** = 重要里程碑用标签标记
5. **实验记录** = 记录实验目的和结果

---

**准备好开始您的第一个实验了吗？** 🚀

```bash
# 创建实验分支
git checkout -b my-first-experiment

# 开始修改代码吧！
```

---

## 📚 相关文档

- **README.md** - 项目总览
- **TRAINING_GUIDE.md** - 训练指南
- **VALIDATION_GUIDE.md** - 验证指南
- **CONFIGURATION_GUIDE.md** - 配置指南
- **QUICK_REFERENCE.md** - 快速命令参考

