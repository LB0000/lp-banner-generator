# トラブルシューティング

## Streamlit Cloud デプロイエラー

### packages.txt エラー: "Unable to locate package #"

**症状:**
```
E: Unable to locate package #
E: Unable to locate package System
E: Unable to locate package packages
```

**原因:**
`packages.txt` にコメント行が含まれていて、apt-get がそれをパッケージ名として解釈している

**解決策:**
1. `packages.txt` からすべてのコメント行と空行を削除
2. パッケージ名のみを記載
3. GitHubにプッシュ
4. Streamlit Cloudで手動再起動

### 手動再起動の方法

1. Streamlit Cloud ダッシュボード (https://share.streamlit.io/) にアクセス
2. アプリを選択
3. 右上の「⋮」(三点リーダー) をクリック
4. **「Reboot app」** を選択

または、

1. アプリの設定画面に移動
2. **「Reboot app」** ボタンをクリック

### GitHubの変更が反映されない場合

**方法1: アプリを再起動**
```
ダッシュボード → アプリ選択 → ⋮ → Reboot app
```

**方法2: アプリを削除して再デプロイ**
```
1. ダッシュボード → アプリ選択 → Settings
2. 一番下の "Delete app" をクリック
3. 削除後、もう一度 "New app" から作り直す
```

**方法3: 空のコミットをプッシュ**
```bash
git commit --allow-empty -m "Trigger redeploy"
git push
```

## 現在のエラーの修正手順

1. **GitHubにプッシュ** (まだの場合):
```bash
cd /Users/kasimagenki/.gemini/antigravity/scratch/lp-banner-generator
git add packages.txt
git commit -m "Fix packages.txt: Remove comments"
git push
```

2. **Streamlit Cloudで手動再起動**:
   - https://share.streamlit.io/ にアクセス
   - アプリ「lp-banner-generator」を選択
   - 右上の「⋮」→「Reboot app」

3. **ログを確認**:
   - デプロイ中のログをリアルタイムで確認
   - エラーが出ていないか確認

## その他のよくあるエラー

### ModuleNotFoundError: No module named 'xxx'

**原因:** `requirements.txt` にパッケージが記載されていない

**解決策:**
```bash
echo "missing-package>=1.0.0" >> requirements.txt
git add requirements.txt
git commit -m "Add missing package"
git push
```

### Playwright not found

**原因:** Playwright のブラウザがインストールされていない

**解決策:**
1. `packages.txt` が正しく設定されているか確認
2. アプリを再起動
3. それでもダメな場合は、`requirements.txt` に以下を追加:
```
playwright>=1.40.0
```

### API Key エラー: "Required environment variable not set"

**原因:** Streamlit Secrets が設定されていない

**解決策:**
1. Streamlit Cloud ダッシュボード → アプリ選択 → Settings
2. "Secrets" セクションに移動
3. 以下を追加:
```toml
FAL_KEY = "your_actual_key_here"
OPENAI_API_KEY = "your_actual_key_here"
```
4. 保存（自動的に再起動される）

### Memory Error / App Crashed

**原因:** 無料プランのメモリ制限（1GB）を超えた

**解決策:**
1. 画像解像度を下げる（2K → 1K）
2. 同時生成数を減らす
3. 有料プランにアップグレード

## デプロイ状態の確認

### アプリの状態
- **Running** (緑): 正常稼働中
- **Sleeping** (黄): スリープ中（アクセスすると起動）
- **Error** (赤): エラー発生中

### ログの見方
```
ダッシュボード → アプリ選択 → "Manage app" → ログが表示される
```

重要なログ:
- `🚀 Starting up repository` - 起動開始
- `📦 Processing dependencies` - パッケージインストール中
- `❗️ Error` - エラー発生
- `✅ App is ready` - 起動完了

## デバッグのコツ

1. **ローカルで先にテスト**:
```bash
./run_local.sh
```
ローカルで動くことを確認してからデプロイ

2. **段階的にデプロイ**:
- 最小構成で動作確認
- 機能を一つずつ追加

3. **ログを詳しく見る**:
- エラーメッセージの全文をコピー
- スタックトレースを確認

## サポートリソース

- Streamlit Community: https://discuss.streamlit.io/
- Streamlit Docs: https://docs.streamlit.io/
- GitHub Issues: プロジェクトのIssueページ
