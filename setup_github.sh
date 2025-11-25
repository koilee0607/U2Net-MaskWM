#!/bin/bash

# GitHub推送设置脚本

cat << 'EOF'

╔════════════════════════════════════════════════════════════════════╗
║           🚀 GitHub推送设置                                        ║
╚════════════════════════════════════════════════════════════════════╝

远程仓库: https://github.com/koilee0607/U2Net-MaskWM.git
本地分支: main
状态: ✅ Credential helper已配置

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

接下来的步骤：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣  创建GitHub Personal Access Token (如果还没有)
   
   访问: https://github.com/settings/tokens
   
   点击: "Generate new token" → "Generate new token (classic)"
   
   设置:
   • Note: U2Net-MaskWM Token
   • Expiration: 90 days
   • 勾选: ☑ repo (全部子选项)
   
   点击: "Generate token"
   
   ⚠️  复制token（格式：ghp_xxxxxx...）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

2️⃣  推送代码到GitHub
   
   执行命令:
   
      git push -u origin main
   
   系统会提示:
   
      Username for 'https://github.com': koilee0607
      Password for 'https://koilee0607@github.com': [粘贴您的token]
   
   ⚠️  Password处粘贴Token，不是GitHub密码！

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

3️⃣  验证推送成功
   
   访问您的仓库查看代码:
   https://github.com/koilee0607/U2Net-MaskWM
   
   应该能看到所有文件已上传！

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 提示
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Credential helper已配置，token只需输入一次
• 以后推送直接 git push 即可
• Token要保密，不要分享给他人

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

准备好后，执行:
   git push -u origin main

EOF

echo ""
read -p "是否现在就执行推送？(y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🚀 开始推送到GitHub..."
    echo ""
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        cat << 'SUCCESS_EOF'

╔════════════════════════════════════════════════════════════════════╗
║           ✅ 推送成功！                                            ║
╚════════════════════════════════════════════════════════════════════╝

🎉 您的代码已成功推送到GitHub！

查看仓库:
   https://github.com/koilee0607/U2Net-MaskWM

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

下一步：开始实验
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

现在您可以：

1. 创建实验分支：
   git checkout -b experiment-v1

2. 修改代码并训练

3. 成功后合并并推送：
   git checkout main
   git merge experiment-v1
   git push

查看完整指南：
   cat GIT_WORKFLOW.md

SUCCESS_EOF
    else
        echo ""
        echo "❌ 推送失败，请检查:"
        echo "   1. Token是否正确"
        echo "   2. 网络连接是否正常"
        echo "   3. 是否有仓库推送权限"
        echo ""
        echo "可以手动重试: git push -u origin main"
    fi
else
    echo ""
    echo "⏸️  稍后推送"
    echo ""
    echo "准备好后执行: git push -u origin main"
fi

