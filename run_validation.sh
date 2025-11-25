#!/bin/bash
# 一键验证脚本

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=========================================="
echo "U2-Net 模型验证"
echo "=========================================="
echo ""

# 配置
MODEL_PATH="checkpoints/u2net_QF75_experiment1/2025_11_24T23_06_06/models/u2net_best_acc.pth"
DATA_ROOT="data/mask_val_data"
SUBFOLDER="QF75"
DEVICE="cuda:6"

# 检查模型文件
if [ ! -f "$MODEL_PATH" ]; then
    echo -e "${YELLOW}⚠️  模型文件不存在: $MODEL_PATH${NC}"
    echo ""
    echo "可用的模型："
    ls -lh checkpoints/u2net_QF75_experiment1/*/models/*.pth 2>/dev/null || echo "  未找到模型文件"
    exit 1
fi

echo -e "${GREEN}✅ 找到模型: $MODEL_PATH${NC}"
echo ""

# 检查验证数据
VAL_COUNT=$(ls $DATA_ROOT/original/$SUBFOLDER/*.jpg 2>/dev/null | wc -l)
if [ $VAL_COUNT -eq 0 ]; then
    echo -e "${YELLOW}⚠️  未找到验证数据: $DATA_ROOT/original/$SUBFOLDER/${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 找到 $VAL_COUNT 张验证图片${NC}"
echo ""

# 询问验证模式
echo "请选择验证模式："
echo "  1) 快速测试（前100张）"
echo "  2) 完整验证（全部 $VAL_COUNT 张）"
echo "  3) 完整验证 + 保存样本图片"
echo ""
read -p "请输入选项 [1/2/3]: " choice

echo ""
echo "开始验证..."
echo ""

case $choice in
    1)
        echo -e "${YELLOW}模式1: 快速测试（前100张）${NC}"
        python validate_u2net.py \
            --model_path "$MODEL_PATH" \
            --data_root "$DATA_ROOT" \
            --subfolder "$SUBFOLDER" \
            --max_samples 100 \
            --device "$DEVICE"
        ;;
    2)
        echo -e "${YELLOW}模式2: 完整验证${NC}"
        python validate_u2net.py \
            --model_path "$MODEL_PATH" \
            --data_root "$DATA_ROOT" \
            --subfolder "$SUBFOLDER" \
            --device "$DEVICE"
        ;;
    3)
        echo -e "${YELLOW}模式3: 完整验证 + 保存样本${NC}"
        python validate_u2net.py \
            --model_path "$MODEL_PATH" \
            --data_root "$DATA_ROOT" \
            --subfolder "$SUBFOLDER" \
            --save_samples \
            --num_save_samples 20 \
            --device "$DEVICE"
        ;;
    *)
        echo "无效选项，默认使用快速测试..."
        python validate_u2net.py \
            --model_path "$MODEL_PATH" \
            --data_root "$DATA_ROOT" \
            --subfolder "$SUBFOLDER" \
            --max_samples 100 \
            --device "$DEVICE"
        ;;
esac

echo ""
echo "=========================================="
echo -e "${GREEN}验证完成！${NC}"
echo "=========================================="
echo ""
echo "查看详细结果："
echo "  cat results/validation/validation_results.txt"
echo ""
if [ -d "results/validation/sample_1" ]; then
    echo "查看样本图片："
    echo "  ls results/validation/sample_*/"
    echo ""
fi

