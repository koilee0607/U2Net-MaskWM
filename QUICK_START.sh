#!/bin/bash
# 快速启动脚本 - MaskWM U2-Net训练

echo "=========================================="
echo "MaskWM U2-Net 训练环境配置与启动"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 步骤1：检查Python版本
echo -e "${YELLOW}[1/6] 检查Python版本...${NC}"
python_version=$(python --version 2>&1)
echo "  $python_version"
if ! python -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
    echo -e "${RED}  ❌ 需要Python 3.8或更高版本${NC}"
    exit 1
fi
echo -e "${GREEN}  ✅ Python版本符合要求${NC}"
echo ""

# 步骤2：安装PyTorch（如果未安装）
echo -e "${YELLOW}[2/6] 检查PyTorch...${NC}"
if ! python -c "import torch" 2>/dev/null; then
    echo -e "${RED}  ❌ PyTorch未安装${NC}"
    echo ""
    echo -e "${YELLOW}  请先安装PyTorch 2.1.2 (CUDA 12.1):${NC}"
    echo "  pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu121"
    echo ""
    echo -e "${YELLOW}  或者访问 https://pytorch.org 选择适合您的版本${NC}"
    exit 1
else
    torch_version=$(python -c "import torch; print(torch.__version__)")
    cuda_available=$(python -c "import torch; print(torch.cuda.is_available())")
    echo "  PyTorch版本: $torch_version"
    echo "  CUDA可用: $cuda_available"
    echo -e "${GREEN}  ✅ PyTorch已安装${NC}"
fi
echo ""

# 步骤3：安装项目依赖
echo -e "${YELLOW}[3/6] 安装项目依赖...${NC}"
if ! python -c "from omegaconf import OmegaConf" 2>/dev/null; then
    echo "  正在安装依赖包..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo -e "${RED}  ❌ 依赖安装失败${NC}"
        exit 1
    fi
else
    echo "  依赖包已安装，跳过..."
fi
echo -e "${GREEN}  ✅ 依赖安装完成${NC}"
echo ""

# 步骤4：验证关键包
echo -e "${YELLOW}[4/6] 验证关键包...${NC}"
failed=0

if python -c "from omegaconf import OmegaConf" 2>/dev/null; then
    echo -e "  ${GREEN}✅ omegaconf${NC}"
else
    echo -e "  ${RED}❌ omegaconf${NC}"
    failed=1
fi

if python -c "from accelerate import Accelerator" 2>/dev/null; then
    echo -e "  ${GREEN}✅ accelerate${NC}"
else
    echo -e "  ${RED}❌ accelerate${NC}"
    failed=1
fi

if python -c "from PIL import Image" 2>/dev/null; then
    echo -e "  ${GREEN}✅ pillow${NC}"
else
    echo -e "  ${RED}❌ pillow${NC}"
    failed=1
fi

if python -c "from torchvision import transforms" 2>/dev/null; then
    echo -e "  ${GREEN}✅ torchvision${NC}"
else
    echo -e "  ${RED}❌ torchvision${NC}"
    failed=1
fi

if [ $failed -eq 1 ]; then
    echo -e "${RED}  有包安装失败，请检查${NC}"
    exit 1
fi
echo ""

# 步骤5：测试数据加载
echo -e "${YELLOW}[5/6] 测试数据加载...${NC}"
if python test_dataset.py; then
    echo -e "${GREEN}  ✅ 数据加载测试通过${NC}"
else
    echo -e "${RED}  ❌ 数据加载测试失败${NC}"
    echo ""
    echo "  请运行以下命令诊断问题："
    echo "    python diagnose_data.py"
    exit 1
fi
echo ""

# 步骤6：显示训练命令
echo -e "${YELLOW}[6/6] 准备开始训练${NC}"
echo ""
echo "=========================================="
echo -e "${GREEN}✅ 环境配置完成！${NC}"
echo "=========================================="
echo ""
echo "🚀 开始训练："
echo ""
echo "  # 前台运行（可以实时看到输出）"
echo "  python train_u2net.py --model_name u2net_QF75"
echo ""
echo "  # 后台运行（推荐长时间训练）"
echo "  nohup python train_u2net.py --model_name u2net_QF75 > training.log 2>&1 &"
echo "  tail -f training.log  # 查看日志"
echo ""
echo "📊 监控训练："
echo ""
echo "  # 启动TensorBoard"
echo "  tensorboard --logdir checkpoints/u2net_QF75/tb_logs --port 6006"
echo ""
echo "📖 详细文档："
echo ""
echo "  cat START_TRAINING_GUIDE.md"
echo ""
echo "=========================================="

