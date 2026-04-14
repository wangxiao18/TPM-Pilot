#!/bin/bash
# TPM-Pilot Factory Initialization Script
# Usage: ./factory_init.sh <code> <name> <type> [admin_password]

set -e

FACTORY_CODE=${1:-"factory-01"}
FACTORY_NAME=${2:-"新工厂"}
FACTORY_TYPE=${3:-"laptop_assembly"}
ADMIN_PASSWORD=${4:-"Admin123"}
API_BASE=${API_BASE:-"http://localhost:80"}

echo "=========================================="
echo "  TPM-Pilot 工厂初始化"
echo "=========================================="
echo "工厂编码: $FACTORY_CODE"
echo "工厂名称: $FACTORY_NAME"
echo "工厂类型: $FACTORY_TYPE"
echo ""

# 1. Create tenant
echo "[1/4] 创建租户..."
TENANT_RESP=$(curl -s -X POST "${API_BASE}/api/v1/tenants/" \
  -H "Content-Type: application/json" \
  -d "{
    \"code\": \"${FACTORY_CODE}\",
    \"name\": \"${FACTORY_NAME}\",
    \"factory_type\": \"${FACTORY_TYPE}\"
  }")

TENANT_ID=$(echo $TENANT_RESP | python3 -c "import sys,json; print(json.load(sys.stdin).get('id',''))" 2>/dev/null || echo "")

if [ -z "$TENANT_ID" ]; then
  echo "  错误: 创建租户失败"
  echo "  响应: $TENANT_RESP"
  exit 1
fi
echo "  租户ID: $TENANT_ID"

# 2. Login as admin (first time setup)
echo "[2/4] 创建管理员账户..."
curl -s -X POST "${API_BASE}/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d "{
    \"tenant_id\": \"${TENANT_ID}\",
    \"username\": \"admin\",
    \"password\": \"${ADMIN_PASSWORD}\",
    \"display_name\": \"系统管理员\",
    \"role\": \"admin\"
  }" > /dev/null

echo "  管理员账号: admin / ${ADMIN_PASSWORD}"

# 3. Import factory template if available
TEMPLATE_FILE="config/factory_templates/${FACTORY_TYPE}.yaml"
if [ -f "$TEMPLATE_FILE" ]; then
  echo "[3/4] 导入工厂模板: ${FACTORY_TYPE}"
  echo "  (模板已内置，无需额外导入)"
else
  echo "[3/4] 未找到工厂模板: ${FACTORY_TYPE} (使用默认配置)"
fi

# 4. Create default knowledge bases
echo "[4/4] 创建默认知识库..."
for KB_NAME in "SOP标准流程" "历史排程模板" "缺陷案例库" "设备知识库"; do
  KB_TYPE=$(echo $KB_NAME | python3 -c "import sys; m={'SOP标准流程':'sop','历史排程模板':'template','缺陷案例库':'defect','设备知识库':'equipment'}; print(m.get(sys.stdin.read().strip(),'other'))" 2>/dev/null || echo "other")
  curl -s -X POST "${API_BASE}/api/v1/knowledge-bases/" \
    -H "Content-Type: application/json" \
    -d "{\"name\": \"${KB_NAME}\", \"kb_type\": \"${KB_TYPE}\"}" > /dev/null 2>&1 || true
  echo "  - ${KB_NAME}"
done

echo ""
echo "=========================================="
echo "  工厂初始化完成!"
echo "=========================================="
echo ""
echo "访问地址: ${API_BASE}"
echo "管理员账号: admin"
echo "管理员密码: ${ADMIN_PASSWORD}"
echo ""
echo "下一步:"
echo "  1. 登录系统"
echo "  2. 上传知识库文档（SOP、历史排程Excel、缺陷案例等）"
echo "  3. 配置LLM API Key（设置 → LLM配置）"
echo "  4. 配置工厂日历（设置 → 工厂日历）"
echo "  5. 安装集成插件（插件管理 → 可用插件）"
echo ""
