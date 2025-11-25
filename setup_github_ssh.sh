#!/bin/bash

# GitHub SSH推送设置脚本

cat << 'EOF'

╔════════════════════════════════════════════════════════════════════╗
║           🔐 GitHub SSH配置 - 自动完成                             ║
╚════════════════════════════════════════════════════════════════════╝

EOF

# 检查SSH密钥是否已添加到GitHub
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "【步骤1】测试SSH连接"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "正在测试GitHub SSH连接..."
echo ""

ssh -T git@github.com 2>&1 | grep -q "successfully authenticated"

if [ $? -eq 0 ]; then
    echo "✅ SSH连接成功！密钥已正确配置。"
    echo ""
else
    # 显示完整输出
    ssh -T git@github.com 2>&1
    echo ""
    echo "⚠️  SSH连接测试："
    echo ""
    read -p "看到 'Hi koilee0607! You've successfully authenticated' 吗？(y/n) " -n 1 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        cat << 'ERROR_EOF'

❌ SSH密钥可能还未添加到GitHub

请确保：
1. 访问: https://github.com/settings/keys
2. 已添加SSH公钥
3. 密钥类型选择: Authentication Key

添加后重新运行此脚本:
   ./setup_github_ssh.sh

ERROR_EOF
        exit 1
    fi
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "【步骤2】切换到SSH远程URL"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 显示当前远程URL
echo "当前远程URL:"
git remote -v
echo ""

# 切换到SSH URL
echo "正在切换到SSH URL..."
git remote set-url origin git@github.com:koilee0607/U2Net-MaskWM.git

if [ $? -eq 0 ]; then
    echo "✅ 已切换到SSH URL"
    echo ""
    echo "新的远程URL:"
    git remote -v
    echo ""
else
    echo "❌ 切换失败"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "【步骤3】推送到GitHub"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

read -p "现在推送代码到GitHub？(y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "🚀 开始推送..."
    echo ""
    
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        cat << 'SUCCESS_EOF'

╔════════════════════════════════════════════════════════════════════╗
║           ✅ 推送成功！                                            ║
╚════════════════════════════════════════════════════════════════════╝

🎉 您的代码已成功推送到GitHub！

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

查看仓库:
   https://github.com/koilee0607/U2Net-MaskWM

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 下一步：开始实验
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

现在您可以：

1. 创建实验分支：
   git checkout -b experiment-v1

2. 修改代码并训练

3. 提交并推送：
   git commit -am "exp: Your changes"
   git push

4. 成功后合并：
   git checkout main
   git merge experiment-v1
   git push

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 查看完整指南:
   cat GIT_WORKFLOW.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 SSH优势
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ 无需输入密码或token
✅ 更安全的认证方式
✅ 一次配置，永久使用
✅ 适合频繁推送

以后推送直接: git push

SUCCESS_EOF
    else
        cat << 'FAIL_EOF'

❌ 推送失败

可能的原因：
1. SSH密钥未正确添加到GitHub
2. 网络连接问题
3. 仓库权限问题

尝试：
1. 重新测试SSH连接: ssh -T git@github.com
2. 检查GitHub密钥设置: https://github.com/settings/keys
3. 手动推送: git push -u origin main

FAIL_EOF
        exit 1
    fi
else
    echo ""
    echo "⏸️  稍后推送"
    echo ""
    echo "准备好后执行: git push -u origin main"
    echo ""
    echo "或重新运行此脚本: ./setup_github_ssh.sh"
fi

echo ""

