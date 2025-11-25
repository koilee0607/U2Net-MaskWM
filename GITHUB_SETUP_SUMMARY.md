# GitHub设置完成摘要

## ✅ 已完成的工作

### 1. 本地Git仓库 ✅

```bash
# 仓库状态
位置: /home/jinli/MaskWM
分支: main
提交: 2次 (91c0484, 1f10992)
文件: 55个文件，8,703行代码
```

**提交历史：**
- `91c0484` - feat: Initial commit - U2Net mask prediction training system
- `1f10992` - docs: Add Git workflow guide and cleanup temp files

### 2. 远程仓库连接 ✅

```bash
远程仓库: https://github.com/koilee0607/U2Net-MaskWM.git
状态: 已添加（未推送）
```

### 3. Git配置 ✅

```bash
# Credential helper已配置
git config --global credential.helper store

# 作用：保存GitHub token，只需输入一次
```

### 4. .gitignore优化 ✅

已排除以下大文件/目录：
- `data/` (3.8GB)
- `checkpoints/` (62MB)
- `results/` (8.8MB)
- `*.pth` 模型文件
- TensorBoard日志
- Python缓存文件

### 5. 辅助工具 ✅

创建了以下文件：
- `GIT_WORKFLOW.md` - Git实验管理完整指南
- `setup_github.sh` - GitHub推送辅助脚本

---

## 📋 下一步：推送到GitHub

### 方式1：使用SSH密钥（推荐）⭐

**优点**：无需token，更安全，一次配置永久使用

#### 步骤1：添加SSH公钥到GitHub

```bash
# 查看公钥
cat ~/.ssh/id_rsa.pub
```

复制输出的公钥，然后：
1. 访问：https://github.com/settings/keys
2. 点击："New SSH key"
3. Title: U2Net-MaskWM
4. Key: 粘贴公钥
5. 点击："Add SSH key"

#### 步骤2：运行自动配置脚本

```bash
./setup_github_ssh.sh
```

脚本会自动：
- 测试SSH连接
- 切换到SSH URL
- 推送代码到GitHub

---

### 方式2：使用Personal Access Token

**适合**：无法使用SSH的环境（某些公司网络）

```bash
./setup_github.sh
```

脚本会：
1. 显示详细指引
2. 询问是否推送
3. 执行推送命令
4. 显示成功/失败信息

### 方式3：手动推送

#### 步骤1：创建GitHub Personal Access Token

1. 访问：https://github.com/settings/tokens
2. 点击："Generate new token" → "Generate new token (classic)"
3. 配置：
   - **Note**: U2Net-MaskWM Token
   - **Expiration**: 90 days（或更长）
   - **Scopes**: 勾选 ☑ `repo`（完整仓库访问）
4. 点击："Generate token"
5. **立即复制token**（格式：`ghp_xxxxxxxxxxxxxx...`）
   ⚠️ 离开页面后无法再查看！

#### 步骤2：推送代码

```bash
git push -u origin main
```

系统提示：
```
Username for 'https://github.com': koilee0607
Password for 'https://koilee0607@github.com': [粘贴您的token]
```

⚠️ **重要**：Password处粘贴的是Token，不是GitHub密码！

#### 步骤3：验证成功

访问仓库查看：https://github.com/koilee0607/U2Net-MaskWM

应该看到所有55个文件已上传！

---

## 🎉 推送成功后的工作流

### 日常开发流程

```bash
# 1. 创建实验分支
git checkout -b experiment-improved-model

# 2. 修改代码
vim models/U2Net_Network.py
vim configs/train/train_u2net.yaml

# 3. 提交修改
git add .
git commit -m "exp: Add attention mechanism"

# 4. 推送实验分支到GitHub
git push -u origin experiment-improved-model

# 5. 训练模型
python train_u2net.py --model_name u2net_exp_improved

# 6. 验证效果
python validate_u2net.py --model_path checkpoints/.../u2net_best_acc.pth

# 7a. 如果成功，合并到main
git checkout main
git merge experiment-improved-model
git push

# 7b. 如果失败，切回main（放弃实验）
git checkout main
# 实验分支保留，供以后参考
```

### 在多台机器上工作

**在新机器上克隆：**
```bash
# 克隆仓库
git clone https://github.com/koilee0607/U2Net-MaskWM.git
cd U2Net-MaskWM

# 安装依赖
pip install -r requirements.txt

# 开始工作
```

**在机器A上修改并推送：**
```bash
git add .
git commit -m "exp: New experiment"
git push
```

**在机器B上同步：**
```bash
git pull
```

---

## 📚 相关文档

- **GIT_WORKFLOW.md** - Git实验管理详细指南
  - 常用命令
  - 最佳实践
  - 故障排除
  - 完整工作流示例

- **README.md** - 项目总览

- **TRAINING_GUIDE.md** - 训练指南

- **VALIDATION_GUIDE.md** - 验证指南

- **CONFIGURATION_GUIDE.md** - 配置指南

- **QUICK_REFERENCE.md** - 快速命令参考

---

## 💡 常见问题

### Q: Token忘记保存了怎么办？
**A**: 重新生成一个新token即可，旧token会自动失效。

### Q: 推送报错"Authentication failed"？
**A**: 
1. 检查token是否正确复制（包括开头的`ghp_`）
2. 确保token权限勾选了`repo`
3. 检查token是否过期

### Q: 以后每次都要输入token吗？
**A**: 不需要！Credential helper已配置，只需输入一次。

### Q: 想撤销某次提交怎么办？
**A**: 
```bash
# 撤销最后一次提交（保留修改）
git reset --soft HEAD~1

# 撤销最后一次提交（丢弃修改）⚠️
git reset --hard HEAD~1
```

### Q: 实验分支如何删除？
**A**:
```bash
# 删除本地分支
git branch -D experiment-name

# 删除远程分支
git push origin --delete experiment-name
```

### Q: 如何查看某个历史版本？
**A**:
```bash
# 查看提交历史
git log --oneline

# 临时切换到某个版本
git checkout <commit-id>

# 返回最新版本
git checkout main
```

### Q: 想用SSH而不是HTTPS？
**A**:
```bash
# 生成SSH密钥
ssh-keygen -t ed25519 -C "your_email@example.com"

# 添加到GitHub: https://github.com/settings/keys

# 切换到SSH URL
git remote set-url origin git@github.com:koilee0607/U2Net-MaskWM.git

# 推送
git push
```

### Q: 如何备份数据和模型？
**A**: Git仓库**不包含**以下大文件（已在.gitignore中排除）：
- `data/` - 训练数据
- `checkpoints/` - 模型权重
- `results/` - 训练结果

这些需要**单独备份**（使用rsync、云存储等）

---

## 🎯 快速命令参考

```bash
# === 查看状态 ===
git status              # 查看修改的文件
git branch              # 查看所有分支
git log --oneline       # 查看提交历史
git remote -v           # 查看远程仓库

# === 分支操作 ===
git checkout main                # 切换到main分支
git checkout -b exp-name         # 创建并切换到新分支
git branch -D exp-name           # 删除分支

# === 提交修改 ===
git add .                        # 添加所有修改
git add file.py                  # 添加特定文件
git commit -m "message"          # 提交
git commit -am "message"         # 添加+提交（仅已跟踪文件）

# === 同步GitHub ===
git push                         # 推送到GitHub
git pull                         # 从GitHub拉取
git push -u origin branch-name   # 推送新分支

# === 合并 ===
git checkout main                # 切换到main
git merge exp-name               # 合并实验分支

# === 对比 ===
git diff                         # 查看未提交的修改
git diff main exp-name           # 对比两个分支

# === 标签 ===
git tag -a v1.0 -m "message"    # 创建标签
git push --tags                  # 推送标签到GitHub
```

---

## 🚀 立即开始

准备好后，执行：

```bash
# 方式1：使用辅助脚本
./setup_github.sh

# 方式2：直接推送
git push -u origin main
```

---

## 📞 需要帮助？

如果遇到问题：
1. 查看 `GIT_WORKFLOW.md` 的故障排除部分
2. 检查GitHub仓库设置
3. 确认token权限正确
4. 检查网络连接

---

**祝您实验顺利！** 🎉

