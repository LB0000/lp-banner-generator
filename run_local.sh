#!/bin/bash

# LP Banner Generator - Local Run Script

echo "========================================="
echo "LP Banner Generator - 起動中"
echo "========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .envファイルが見つかりません"
    echo ""
    echo "以下のコマンドで作成してください:"
    echo "  cp .env.example .env"
    echo ""
    echo "その後、.envファイルを編集してAPIキーを設定してください"
    exit 1
fi

# Check if API keys are set
source .env

if [ -z "$FAL_KEY" ] || [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  APIキーが設定されていません"
    echo ""
    echo ".envファイルを編集して以下を設定してください:"
    echo "  FAL_KEY=your_fal_api_key"
    echo "  OPENAI_API_KEY=your_openai_api_key"
    exit 1
fi

# Check if dependencies are installed
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "⚠️  依存関係がインストールされていません"
    echo ""
    echo "以下のコマンドでインストールしてください:"
    echo "  pip3 install -r requirements.txt"
    echo "  playwright install chromium"
    exit 1
fi

# Run Streamlit
echo "✅ 起動中..."
echo ""
echo "ブラウザで開く: http://localhost:8501"
echo ""
echo "終了するには Ctrl+C を押してください"
echo ""

streamlit run app.py
