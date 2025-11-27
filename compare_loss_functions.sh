#!/bin/bash
# U2-Net 损失函数对比测试脚本
# 对比 BCE vs BCE+IoU 的训练效果

set -e

echo "=========================================="
echo "   U2-Net 损失函数对比测试"
echo "=========================================="
echo ""
echo "此脚本将分别训练两个版本："
echo "  1. 纯BCE损失（原始U2-Net标准配置）"
echo "  2. BCE+IoU损失（实验性配置）"
echo ""
echo "每个版本训练1000步，便于快速对比"
echo ""

# 检查环境
if ! command -v python &> /dev/null; then
    echo "❌ 错误: Python未找到，请先激活环境"
    exit 1
fi

# 检查数据集
if [ ! -d "data/mask_training_data" ]; then
    echo "❌ 错误: 数据集不存在: data/mask_training_data"
    exit 1
fi

echo "✅ 环境检查通过"
echo ""

# 选择测试模式
echo "请选择测试模式:"
echo "  1. 快速测试 (1000步)"
echo "  2. 完整对比 (10000步)"
echo "  3. 自定义步数"
read -p "请输入选项 [1-3]: " mode

case $mode in
    1)
        steps=1000
        echo "✅ 选择: 快速测试 ($steps 步)"
        ;;
    2)
        steps=10000
        echo "✅ 选择: 完整对比 ($steps 步)"
        ;;
    3)
        read -p "请输入训练步数: " steps
        echo "✅ 选择: 自定义 ($steps 步)"
        ;;
    *)
        echo "❌ 无效选项，使用默认: 1000步"
        steps=1000
        ;;
esac

echo ""

# 创建临时配置文件
CONFIG_BCE="/tmp/train_u2net_compare_bce.yaml"
CONFIG_BCE_IOU="/tmp/train_u2net_compare_bce_iou.yaml"

cat > $CONFIG_BCE << EOF
device: "cuda:6"
num_training_steps: $steps
num_save_steps: $(($steps / 2))
dataset_path: data/mask_training_data
subfolder: QF75
batch_size: 16
lr: 0.0001
use_scheduler: cosine
image_size: 256
loss_type: bce

stage1_steps: $steps
stage2_steps: $steps

use_tensorboard: true
tb_log_interval: 10

save_best_model: true
best_model_check_interval: 50
save_latest_interval: $(($steps / 2))
EOF

cat > $CONFIG_BCE_IOU << EOF
device: "cuda:6"
num_training_steps: $steps
num_save_steps: $(($steps / 2))
dataset_path: data/mask_training_data
subfolder: QF75
batch_size: 16
lr: 0.0001
use_scheduler: cosine
image_size: 256
loss_type: bce_iou

stage1_steps: $steps
stage2_steps: $steps

use_tensorboard: true
tb_log_interval: 10

save_best_model: true
best_model_check_interval: 50
save_latest_interval: $(($steps / 2))
EOF

echo "==========================================";
echo "【第1轮】训练纯BCE版本"
echo "==========================================";
echo ""

python train_u2net.py \
    --model_name u2net_compare_bce \
    --config_path $CONFIG_BCE

echo ""
echo "✅ 纯BCE版本训练完成"
echo ""

echo "==========================================";
echo "【第2轮】训练BCE+IoU版本"
echo "==========================================";
echo ""

python train_u2net.py \
    --model_name u2net_compare_bce_iou \
    --config_path $CONFIG_BCE_IOU

echo ""
echo "✅ BCE+IoU版本训练完成"
echo ""

echo "=========================================="
echo "   对比测试完成！"
echo "=========================================="
echo ""
echo "📊 查看结果对比："
echo ""
echo "1. 查看训练日志:"
echo "   tail -50 checkpoints/u2net_compare_bce/*/train_log.txt"
echo "   tail -50 checkpoints/u2net_compare_bce_iou/*/train_log.txt"
echo ""
echo "2. TensorBoard可视化对比:"
echo "   tensorboard --logdir=checkpoints --port=6006"
echo "   在浏览器中打开 TensorBoard 可以直观对比两个版本的损失和准确率曲线"
echo ""
echo "3. 关键指标对比:"
echo ""
echo "【纯BCE版本】"
grep -A 2 "Best Accuracy" checkpoints/u2net_compare_bce/*/train_log.txt | tail -3
echo ""
echo "【BCE+IoU版本】"
grep -A 2 "Best Accuracy" checkpoints/u2net_compare_bce_iou/*/train_log.txt | tail -3
echo ""

# 清理临时配置文件
rm -f $CONFIG_BCE $CONFIG_BCE_IOU

echo "✅ 对比测试脚本执行完毕"

