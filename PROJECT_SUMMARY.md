# LP Banner Generator - プロジェクトサマリー

## プロジェクト概要

LP URLを入力すると、AIが内容を解析して20案の広告バナー（1080×1080）を自動生成。気に入った案だけを縦長2サイズ（9:16、4:5）に展開できるツール。

**作成日**: 2026-01-09
**バージョン**: V1.0
**実装書**: [docs/TASK.md](docs/TASK.md)

## 実装状況

✅ **すべての機能が実装完了**

### コア機能
- [x] LP自動取得・解析（Playwright）
- [x] AIコンセプト生成（6候補→上位2採用）
- [x] 自動校正・誤字対策
- [x] 背景画像生成（fal.ai Nano Banana Pro）
- [x] 10種デザインテンプレート
- [x] バナー描画（HTML→PNG）
- [x] 自動評価（3指標スコアリング）
- [x] 縦長展開（9:16/4:5選択可能）
- [x] Google Drive/Sheets保存（オプション）

### UI/UX
- [x] Streamlit UI（新規生成画面）
- [x] 縦長展開画面
- [x] プログレス表示
- [x] スコア表示・並び替え
- [x] 複数選択機能

### デプロイ対応
- [x] Streamlit Cloud対応
- [x] 環境変数/Secrets対応
- [x] エラーハンドリング
- [x] 再試行ロジック

## ファイル構成

```
lp-banner-generator/
├── app.py                          # メインアプリケーション
├── requirements.txt                # Python依存関係
├── packages.txt                    # システムパッケージ（Streamlit Cloud用）
├── setup.sh                        # セットアップスクリプト
├── run_local.sh                    # ローカル実行スクリプト
├── .env.example                    # 環境変数テンプレート
├── .gitignore                      # Git除外設定
│
├── src/                            # コアモジュール
│   ├── __init__.py
│   ├── schema.py                   # データモデル
│   ├── utils.py                    # ユーティリティ
│   ├── scraper.py                  # LP取得
│   ├── text_ai.py                  # テキスト生成・校正
│   ├── fal_client.py               # fal.ai API
│   ├── banner_specs.py             # バナー仕様管理
│   ├── renderer.py                 # バナー描画
│   ├── evaluator.py                # バナー評価
│   └── storage.py                  # Drive/Sheets保存
│
├── templates/                      # デザインテンプレート
│   └── README.md                   # テンプレート説明
│
├── .streamlit/                     # Streamlit設定
│   ├── config.toml                 # UI設定
│   └── secrets.toml.example        # Secrets例
│
├── docs/                           # ドキュメント
│   ├── TASK.md                     # 実装書（要件定義）
│   ├── API_COST.md                 # コスト計算
│   ├── DEPLOYMENT.md               # デプロイ詳細
│   └── WEB_DEPLOY.md               # Web動作確認ガイド
│
├── assets/runs/                    # 生成データ（.gitignore）
│   └── <run_id>/
│       ├── lp/                     # LP情報
│       ├── out/                    # 完成バナー
│       └── spec/                   # バナー仕様JSON
│
├── README.md                       # メインドキュメント
├── QUICKSTART.md                   # クイックスタート
└── PROJECT_SUMMARY.md              # このファイル
```

## 技術スタック

| カテゴリ | 技術 | 用途 |
|---------|------|------|
| UI | Streamlit | Webアプリケーション |
| LP取得 | Playwright | ブラウザ自動化 |
| テキストAI | OpenAI GPT-4o | コンセプト生成・評価・校正 |
| 画像生成 | fal.ai Nano Banana Pro | 背景画像生成 |
| 画像編集 | fal.ai Nano Banana Pro Edit | 縦長拡張 |
| 描画 | Playwright + HTML/CSS | テキスト合成 |
| 保存 | Google Drive/Sheets API | クラウド保存 |

## 生成フロー

```
1. LP取得 (30秒)
   ↓
2. コンセプト生成 (30秒)
   - 6候補生成 → 評価 → 上位2採用
   ↓
3. 20案の仕様作成 (即時)
   - 2コンセプト × 10テンプレ = 20案
   ↓
4. 背景生成 (60-90秒)
   - fal.ai で20枚の背景を生成
   ↓
5. バナー描画 (30秒)
   - HTML/CSSで文字を重ねて描画
   ↓
6. 評価 (30秒)
   - Vision AIで3指標評価
   ↓
7. 表示 (即時)
   - スコア順で20枚表示

【オプション: 縦長展開】
8. 選択 (ユーザー操作)
   ↓
9. 縦長背景生成 (選択枚数 × 2サイズ)
   - 背景をAIで9:16/4:5に拡張
   ↓
10. 縦長描画 (即時)
    - テキストを再配置して描画
```

## API使用回数・コスト

### 1 run あたり

| API | 回数 | コスト概算 |
|-----|------|-----------|
| fal.ai (1080×1080背景) | 20回 | $0.08 |
| fal.ai (縦長背景) | S × 選択サイズ数 | $0.004/枚 |
| OpenAI (テキスト) | 8-10回 | $0.05 |
| OpenAI (Vision評価) | 20回 | $0.05 |

**合計**: 約 $0.18-0.30 / run
（Sは選択枚数、両サイズ選択時は S×2）

詳細: [docs/API_COST.md](docs/API_COST.md)

## デプロイオプション

### 1. ローカル実行
```bash
./setup.sh
./run_local.sh
```

### 2. Streamlit Cloud（無料・推奨）
- 5分でデプロイ可能
- ガイド: [docs/WEB_DEPLOY.md](docs/WEB_DEPLOY.md)

### 3. Heroku / Cloud Run
- より安定・高性能
- ガイド: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

## 設定可能な項目

### UIで変更可能
- コンセプト候補数（デフォルト: 6）
- 最終コンセプト数（デフォルト: 2）
- 縦長サイズ選択（9:16、4:5、両方）

### コードで変更可能
- テキスト上限（見出し18文字、補足30文字、CTA8文字）
  → [src/schema.py](src/schema.py) の `DEFAULT_TEXT_LIMITS`
- テンプレートレイアウト
  → [src/banner_specs.py](src/banner_specs.py) の `TEMPLATE_CONFIGS`
- 画像解像度（デフォルト: 2K）
  → [src/fal_client.py](src/fal_client.py)

## 既知の制限事項

### V1での制限
- 日本語のみ対応
- テンプレートは10種固定（T01-T10）
- 同時ログイン・並列実行は非対応
- Google Drive/Sheets連携はオプション

### Streamlit Cloud固定の制限
- メモリ: 1GB（無料プラン）
- 実行時間: 長時間処理でタイムアウトの可能性
- Playwright: 一部ブラウザ機能に制限

## 今後の拡張案

### 機能追加
- [ ] 複数LP一括処理
- [ ] 生成履歴の保存・検索
- [ ] テンプレートのカスタマイズUI
- [ ] A/Bテスト機能
- [ ] 他言語対応

### パフォーマンス
- [ ] 背景生成の並列化
- [ ] 画像キャッシング
- [ ] 評価のオプション化

### UI/UX
- [ ] ドラッグ&ドロップでの選択
- [ ] バナープレビューの拡大表示
- [ ] 生成パラメータのプリセット

## テスト状況

### 単体テスト
- [ ] データモデルのバリデーション
- [ ] ユーティリティ関数
- [ ] テキスト短縮ロジック

### 統合テスト
- [x] エンドツーエンドフロー（手動確認）
- [ ] エラーハンドリング（自動テスト）
- [ ] 再試行ロジック（自動テスト）

### 回帰テスト
- [ ] 10種テンプレートの表示崩れチェック
- [ ] 3サイズでの文字はみ出しチェック

## ドキュメント

| ドキュメント | 内容 |
|-------------|------|
| [README.md](README.md) | メインドキュメント・セットアップ手順 |
| [QUICKSTART.md](QUICKSTART.md) | 5分で起動する手順 |
| [docs/TASK.md](docs/TASK.md) | 実装書（要件定義） |
| [docs/WEB_DEPLOY.md](docs/WEB_DEPLOY.md) | Web動作確認ガイド |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | デプロイ詳細ガイド |
| [docs/API_COST.md](docs/API_COST.md) | コスト計算・試算 |
| [templates/README.md](templates/README.md) | テンプレート説明 |

## 依存関係

主要パッケージ（[requirements.txt](requirements.txt)）:
- streamlit >= 1.28.0
- playwright >= 1.40.0
- openai >= 1.3.0
- fal-client >= 0.4.0
- beautifulsoup4 >= 4.12.0
- Pillow >= 10.0.0
- google-api-python-client >= 2.100.0

## ライセンス・利用条件

社内ツールとして使用。

## サポート・問い合わせ

- バグ報告: GitHubでIssue作成
- 質問: README.mdのトラブルシューティングを参照

## 変更履歴

### V1.0 (2026-01-09)
- 初回リリース
- 20枚生成 + 縦長展開機能
- Streamlit Cloud対応
