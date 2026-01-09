# Web上で動作確認する方法

LP Banner Generatorをweb上で動作確認するための最速の手順です。

## 最速デプロイ: Streamlit Cloud（5分）

### 前提条件
- GitHubアカウント
- fal.ai APIキー
- OpenAI APIキー

### ステップ1: GitHubにプッシュ

```bash
# 現在のディレクトリで
git init
git add .
git commit -m "Initial commit: LP Banner Generator"

# GitHubで新しいリポジトリを作成してから
git remote add origin https://github.com/yourusername/lp-banner-generator.git
git branch -M main
git push -u origin main
```

### ステップ2: Streamlit Cloudにデプロイ

1. https://share.streamlit.io/ にアクセス
2. GitHubでサインイン
3. 「New app」をクリック
4. 設定:
   - **Repository**: `yourusername/lp-banner-generator`
   - **Branch**: `main`
   - **Main file path**: `app.py`
5. 「Advanced settings」をクリック
6. 「Secrets」に以下を貼り付け:

```toml
FAL_KEY = "your_fal_api_key_here"
OPENAI_API_KEY = "your_openai_api_key_here"
```

7. 「Deploy!」をクリック

### ステップ3: 待つ（2-3分）

デプロイが完了すると、URLが発行されます:
`https://yourusername-lp-banner-generator.streamlit.app`

### ステップ4: 動作確認

1. 発行されたURLにアクセス
2. サイドバーで実行者名を入力
3. テスト用LP URL を入力（例: https://example.com）
4. 「生成開始」をクリック

## トラブルシューティング

### Playwrightエラー

**症状**: `Playwright not found` や `Browser not installed`

**解決策**:
1. `packages.txt` が正しくリポジトリに含まれているか確認
2. Streamlit Cloudでアプリを再起動（Reboot app）
3. それでもダメな場合は、一度アプリを削除して再デプロイ

### APIキーエラー

**症状**: `Required environment variable not set: FAL_KEY`

**解決策**:
1. Streamlit Cloudの App settings → Secrets を確認
2. 以下の形式で正しく設定されているか確認:
```toml
FAL_KEY = "sk-xxxxx"
OPENAI_API_KEY = "sk-xxxxx"
```
3. 設定後、アプリは自動的に再起動されます

### メモリ不足

**症状**: アプリがクラッシュする、生成途中で止まる

**解決策**:
1. 画像解像度を下げる（app.py内で設定変更）
2. コンセプト数を減らす（サイドバーで設定）
3. Streamlit Cloud有料プランにアップグレード

### タイムアウト

**症状**: `TimeoutError` や処理が途中で止まる

**解決策**:
1. Streamlit Cloudの無料プランには実行時間制限があります
2. 以下を試す:
   - 背景生成の解像度を下げる
   - 生成枚数を減らす（テンプレ数を削減）
3. 長時間処理が必要な場合は、Google Cloud Run等を検討

## ローカルでテスト（デプロイ前推奨）

web上にデプロイする前に、ローカルで動作確認することを推奨します。

```bash
# セットアップ
./setup.sh

# .envを編集してAPIキーを設定
nano .env

# 起動
./run_local.sh
```

ブラウザで `http://localhost:8501` にアクセス。

## デプロイ状況の確認

Streamlit Cloudダッシュボードで以下を確認できます:
- アプリの状態（Running / Sleeping / Error）
- ログ（エラーメッセージ）
- リソース使用状況（CPU、メモリ）
- アクセス統計

## セキュリティ注意

### 公開範囲
- デフォルトでは全世界に公開されます
- 社内専用にする場合:
  1. Streamlit Cloud有料プランで認証設定
  2. または、プライベートリポジトリを使用

### APIキー保護
- **絶対にGitHubにコミットしない**
- Streamlit Secretsを使用
- `.gitignore`で`.env`と`secrets.toml`が除外されていることを確認

## コスト

### Streamlit Cloud
- **無料プラン**:
  - 1つのプライベートアプリ
  - 無制限のパブリックアプリ
  - 1GBメモリ
  - コミュニティサポート

- **有料プラン** ($20/月):
  - 無制限のプライベートアプリ
  - より大きいリソース
  - 認証機能
  - 優先サポート

### API使用料
- fal.ai: 〜$0.15 / run（20枚生成）
- OpenAI: 〜$0.10 / run
- 詳細: [API_COST.md](API_COST.md)

## 次のステップ

### 機能追加
- 認証機能の追加
- バッチ処理機能
- 過去の生成履歴表示

### パフォーマンス最適化
- 画像キャッシング
- 並列処理の最適化
- プログレス表示の改善

### 本番運用
- ログ監視の設定
- エラー通知の設定
- 定期バックアップ

## サポート

問題が発生した場合:
1. Streamlit Cloudのログを確認
2. [DEPLOYMENT.md](DEPLOYMENT.md)の詳細ガイドを参照
3. GitHubでIssueを作成

## 参考リンク

- Streamlit Cloud: https://share.streamlit.io/
- Streamlit ドキュメント: https://docs.streamlit.io/
- fal.ai ドキュメント: https://fal.ai/docs
- OpenAI ドキュメント: https://platform.openai.com/docs
