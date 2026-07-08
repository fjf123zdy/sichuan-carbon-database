#!/bin/bash
# 四川省碳库数据可视化仪表盘 — 启动脚本
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=============================="
echo "  四川省碳库数据可视化平台"
echo "=============================="
echo ""
echo "正在启动 Streamlit 服务器..."
echo "浏览器将自动打开 http://localhost:8501"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

./venv/bin/streamlit run app.py
