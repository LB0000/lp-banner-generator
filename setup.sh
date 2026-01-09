#!/bin/bash

# LP Banner Generator - Setup Script

echo "========================================="
echo "LP Banner Generator - セットアップ"
echo "========================================="
echo ""

# Check Python version
echo "1. Pythonバージョンを確認中..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Python $python_version"
echo ""

# Install Python dependencies
echo "2. Python依存関係をインストール中..."
pip3 install -r requirements.txt
echo ""

# Install Playwright browsers
echo "3. Playwright Chromiumをインストール中..."
playwright install chromium
echo ""

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "4. .envファイルを作成中..."
    cp .env.example .env
    echo "   .envファイルを作成しました"
    echo "   ⚠️  .envファイルを編集してAPIキーを設定してください"
else
    echo "4. .envファイルは既に存在します"
fi
echo ""

# Create necessary directories
echo "5. ディレクトリを作成中..."
mkdir -p assets/runs
mkdir -p templates
echo "   完了"
echo ""

echo "========================================="
echo "セットアップ完了！"
echo "========================================="
echo ""
echo "次のステップ:"
echo "1. .envファイルを編集してAPIキーを設定"
echo "   - FAL_KEY (必須)"
echo "   - OPENAI_API_KEY (必須)"
echo ""
echo "2. アプリケーションを起動:"
echo "   streamlit run app.py"
echo ""
echo "3. オプション: Google Drive/Sheets連携"
echo "   - credentials.jsonを配置"
echo "   - .envにDrive/Sheets IDを設定"
echo ""
