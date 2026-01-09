# デプロイガイド

LP Banner Generatorをweb上で動かす方法です。

## オプション1: Streamlit Cloud（推奨・無料）

最も簡単な方法です。

### 手順

1. **GitHubにプッシュ**

```bash
# 新しいGitHubリポジトリを作成してから
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/lp-banner-generator.git
git push -u origin main
```

2. **Streamlit Cloudにデプロイ**

- https://share.streamlit.io/ にアクセス
- GitHubでログイン
- "New app" をクリック
- リポジトリを選択（lp-banner-generator）
- Main file path: `app.py`
- "Deploy" をクリック

3. **環境変数（Secrets）を設定**

Streamlit Cloud のダッシュボードで:
- App settings → Secrets
- 以下を追加:

```toml
FAL_KEY = "your_fal_api_key"
OPENAI_API_KEY = "your_openai_api_key"

# オプション（Google Drive/Sheets使用時）
GOOGLE_DRIVE_FOLDER_ID = "your_folder_id"
GOOGLE_SHEETS_ID = "your_sheets_id"
```

4. **デプロイ完了**

数分後、URLが発行されます（例: `https://yourusername-lp-banner-generator.streamlit.app`）

### 注意点

- **Playwrightの制約**: Streamlit Cloudでは一部のブラウザ機能に制限がある場合があります
- **実行時間制限**: 長時間の処理はタイムアウトする可能性があります
- **メモリ制限**: 無料プランは1GBまで

## オプション2: Heroku

より安定したデプロイ。

### 必要なファイル

`Procfile`:
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

`runtime.txt`:
```
python-3.10.12
```

### 手順

```bash
# Heroku CLIインストール後
heroku login
heroku create your-app-name
heroku buildpacks:add --index 1 https://github.com/heroku/heroku-buildpack-apt
heroku buildpacks:add --index 2 heroku/python
git push heroku main

# 環境変数設定
heroku config:set FAL_KEY=your_key
heroku config:set OPENAI_API_KEY=your_key
```

## オプション3: Google Cloud Run

最も柔軟な選択肢。

### Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    wget \\
    gnupg \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
COPY packages.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright
RUN playwright install-deps chromium
RUN playwright install chromium

# Copy application
COPY . .

# Expose port
EXPOSE 8501

# Run app
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### デプロイ

```bash
# Google Cloud SDK設定後
gcloud builds submit --tag gcr.io/PROJECT_ID/lp-banner-generator
gcloud run deploy lp-banner-generator \\
  --image gcr.io/PROJECT_ID/lp-banner-generator \\
  --platform managed \\
  --region asia-northeast1 \\
  --allow-unauthenticated \\
  --set-env-vars FAL_KEY=xxx,OPENAI_API_KEY=xxx
```

## オプション4: ローカルネットワーク公開

社内でのみ使う場合。

### ngrok使用

```bash
# ngrokインストール後
streamlit run app.py &
ngrok http 8501
```

生成されたURLを共有すれば、インターネット経由でアクセス可能。

### Tailscale使用

```bash
# Tailscaleインストール・設定後
streamlit run app.py --server.address=0.0.0.0
```

Tailscaleネットワーク内の他のデバイスから `http://your-machine-ip:8501` でアクセス。

## 環境変数の管理

### Streamlit Secrets（推奨）

Streamlit Cloudでは自動的に `.streamlit/secrets.toml` から読み込まれます。

ローカル開発用に `.streamlit/secrets.toml` を作成:

```toml
FAL_KEY = "your_key"
OPENAI_API_KEY = "your_key"
```

コードで読み込む:
```python
import streamlit as st
fal_key = st.secrets.get("FAL_KEY", os.getenv("FAL_KEY"))
```

### 環境変数ファイル

`.env` ファイル（本番では使わない）:
```env
FAL_KEY=xxx
OPENAI_API_KEY=xxx
```

## トラブルシューティング

### Playwright エラー（Streamlit Cloud）

`packages.txt` に必要なシステムパッケージが含まれているか確認。

### メモリ不足

- 画像解像度を下げる（2K → 1K）
- 同時生成数を減らす
- より大きなインスタンスにアップグレード

### タイムアウト

- Streamlit Cloudは実行時間に制限があります
- 長時間処理が必要な場合は、Cloud Run等を検討

## セキュリティ

### APIキーの保護

- **絶対にGitにコミットしない**（`.gitignore`で除外済み）
- Streamlit Secretsまたは環境変数を使用
- 本番環境では secrets manager を使用（AWS Secrets Manager, GCP Secret Manager等）

### アクセス制限

社内専用にする場合:
- 認証を追加（streamlit-authenticator等）
- VPNやIP制限を設定
- プライベートネットワークにデプロイ

## コスト管理

### Streamlit Cloud
- 無料プラン: 1アプリ、制限あり
- 有料プラン: $20/月〜

### Cloud Run
- 従量課金
- 月間 $5-50（使用量による）

### API コスト
- fal.ai: $0.10-0.17 / run
- OpenAI: $0.05-0.15 / run
- 詳細: [API_COST.md](API_COST.md)

## 推奨構成

**開発環境**: ローカル（`.env`使用）
**検証環境**: Streamlit Cloud（無料）
**本番環境**: Google Cloud Run（安定性重視）or Streamlit Cloud（簡単さ重視）

## 次のステップ

1. まずはローカルでテスト
2. Streamlit Cloudで動作確認
3. 必要に応じてCloud Runへ移行
