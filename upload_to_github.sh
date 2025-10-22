#!/bin/bash

# 缠论交易系统 - GitHub上传脚本

echo "🚀 开始上传缠论交易系统到GitHub..."

# 检查Git状态
echo "📋 检查Git状态..."
git status

# 显示提交历史
echo "📝 显示提交历史..."
git log --oneline -5

# 提示用户创建GitHub仓库
echo ""
echo "🔗 请先在GitHub上创建新仓库:"
echo "   1. 访问 https://github.com/new"
echo "   2. 仓库名称: chanluan-trading"
echo "   3. 描述: 基于缠论理论的数字货币量化交易系统"
echo "   4. 选择 Public 或 Private"
echo "   5. 不要初始化README、.gitignore或LICENSE（我们已经有了）"
echo ""

# 获取用户输入
read -p "请输入GitHub仓库URL (例如: https://github.com/username/chanluan-trading.git): " REPO_URL

if [ -z "$REPO_URL" ]; then
    echo "❌ 未提供仓库URL，退出"
    exit 1
fi

# 添加远程仓库
echo "🔗 添加远程仓库..."
git remote add origin $REPO_URL

# 推送到GitHub
echo "📤 推送到GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 上传成功！"
    echo "📋 项目信息:"
    echo "   - 仓库地址: $REPO_URL"
    echo "   - 主分支: main"
    echo "   - 提交数量: $(git rev-list --count HEAD)"
    echo ""
    echo "🔍 项目特点:"
    echo "   ✅ 完整的缠论分析系统"
    echo "   ✅ 多级别笔分析"
    echo "   ✅ 状态管理和持久化"
    echo "   ✅ Redis+MySQL存储架构"
    echo "   ✅ Docker容器化部署"
    echo "   ✅ 健康监控和告警"
    echo "   ✅ 完整的测试和文档"
    echo ""
    echo "🚀 下一步:"
    echo "   1. 访问仓库页面查看项目"
    echo "   2. 设置仓库描述和标签"
    echo "   3. 邀请协作者（如需要）"
    echo "   4. 开始使用和贡献"
else
    echo "❌ 上传失败，请检查网络连接和仓库权限"
    exit 1
fi
