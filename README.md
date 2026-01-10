# LP Banner Generator

LP URLから広告バナーを自動生成するツール。LPの内容を解析し、日本語コピーを作成して、デザイン重視の広告バナーを10案生成します。気に入った案だけを縦長2サイズ（9:16、4:5）に展開できます。

## 特徴

- **自動LP解析**: Playwrightでページを取得し、タイトル・見出し・CTA候補を自動抽出
- **AIコピー生成**: Gemini 2.5 Pro（最高性能の安定版モデル）で訴求角度の異なるコンセプトを生成・評価
- **誤字対策**: コピー生成後に校正を実施し、文字量超過時は自動短縮
- **デザイン重視**: Gemini 3 Pro Image Preview (Nano Banana Pro)で2K解像度の高品質な背景を生成し、テキストはシステム側で確定描画
- **10種テンプレート**: 見出し強調、CTA強調、シンプルなど多様なデザインパターン
- **縦長展開**: 1:1で作成したバナーを9:16と4:5に自動展開（選択可能）
- **自動評価**: 生成したバナーをクリック誘導力・視覚的インパクト・メッセージ伝達力で評価

## 出力仕様

### 初回生成
- サイズ: 1080×1080
- 本数: 10枚（コンセプト1個 × テンプレ10種）

### 縦長展開
- サイズ: 1080×1920（9:16）、1080×1350（4:5）
- 本数: 選択枚数 × 選択サイズ数
- 方式: 背景をAIで拡張し、テキストを再配置して描画

## 技術スタック

- **UI**: Streamlit
- **LP取得**: Playwright
- **テキスト生成**: Google Gemini 2.5 Pro（最高性能・安定版）
- **画像生成**: Gemini 3 Pro Image Preview (Nano Banana Pro) - 2K解像度対応
- **画像評価**: Gemini 2.5 Pro Vision
- **保存**: Google Drive & Sheets（オプション）

### 💡 Gemini完全移行
- **コスト**: OpenAI + fal.aiより60-70%削減
- **日本語**: 自然なコピー生成
- **シンプル**: APIキー1つで完結（外部サービス不要）
- **設定方法**: [Gemini設定ガイド](docs/GEMINI_SETUP.md)

## クイックスタート

### Web上で動作確認（5分）

Streamlit Cloudを使って最速でデプロイ:
👉 **[Web動作確認ガイド](docs/WEB_DEPLOY.md)**

### ローカル実行（推奨）

詳細は [QUICKSTART.md](QUICKSTART.md) を参照。

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. Playwrightのインストール

```bash
playwright install chromium
```

### 3. 環境変数の設定

`.env.example`をコピーして`.env`を作成し、APIキーを設定:

```bash
cp .env.example .env
```

`.env`ファイルを編集:

**推奨: Gemini完全移行（最もコスパ良）**
```env
# 必須（これだけでOK！）
GEMINI_API_KEY=your_gemini_api_key_here

# オプション（Google Drive/Sheets保存を使う場合）
GOOGLE_DRIVE_FOLDER_ID=your_drive_folder_id
GOOGLE_SHEETS_ID=your_sheets_id
```

**または: OpenAI使用（フォールバック）**
```env
# 必須
OPENAI_API_KEY=your_openai_api_key_here
```

詳細: [Gemini設定ガイド](docs/GEMINI_SETUP.md)

### 4. Google Drive/Sheets設定（オプション）

Drive/Sheetsへの自動アップロードを使う場合:

1. Google Cloud Consoleでサービスアカウントを作成
2. Drive API、Sheets APIを有効化
3. サービスアカウントキー（JSON）をダウンロード
4. プロジェクトルートに`credentials.json`として保存
5. DriveフォルダとSheetsをサービスアカウントと共有

## 実行方法

```bash
streamlit run app.py
```

ブラウザで `http://localhost:8501` にアクセス

## 使い方

### 新規生成

1. サイドバーで実行者名を入力
2. LP URLを入力
3. 「生成開始」をクリック
4. 10枚のバナーが生成され、スコア順で表示されます

### 縦長展開

1. 新規生成タブで気に入ったバナーを選択（複数可）
2. 「縦長展開」タブに移動
3. 生成サイズ（9:16、4:5）を選択
4. 「縦長バナーを生成」をクリック

## ディレクトリ構造

```
lp-banner-generator/
├── app.py                  # Streamlitアプリ
├── requirements.txt        # 依存関係
├── .env                    # 環境変数（作成必要）
├── .env.example            # 環境変数テンプレート
├── credentials.json        # Google認証情報（オプション）
├── src/
│   ├── schema.py          # データモデル
│   ├── utils.py           # ユーティリティ関数
│   ├── scraper.py         # LP取得
│   ├── text_ai.py         # テキスト生成・校正（Gemini 2.5 Pro）
│   ├── image_client.py    # 画像生成（Gemini 3 Pro Image）
│   ├── banner_specs.py    # バナー仕様管理
│   ├── renderer.py        # バナー描画
│   ├── evaluator.py       # バナー評価（Gemini 2.5 Pro Vision）
│   └── storage.py         # Drive/Sheets保存
├── templates/
│   └── README.md          # テンプレート説明
└── assets/
    └── runs/              # 実行ごとのデータ
        └── <run_id>/
            ├── lp/        # LP情報
            ├── bg/        # 背景画像
            ├── out/       # 完成バナー
            └── spec/      # バナー仕様JSON
```

## 生成コスト

Gemini APIコール数（1回のrun）:

- テキスト生成: 2-3回（コンセプト生成・評価・校正）
- 画像生成: 10回（1080×1080背景、2K解像度）
- 画像評価: 0-10回（オプション設定による）
- 縦長展開: 選択枚数S × 2回（9:16と4:5の背景拡張）

**コスト削減**: OpenAI + fal.ai構成より60-70%削減
詳細は [Gemini設定ガイド](docs/GEMINI_SETUP.md) を参照

## 設定のカスタマイズ

### コンセプト生成数

サイドバーの「高度な設定」で変更可能:
- コンセプト候補数（デフォルト: 6）
- 最終コンセプト数（デフォルト: 2）

### テキスト上限

`src/schema.py`の`DEFAULT_TEXT_LIMITS`を編集:

```python
DEFAULT_TEXT_LIMITS = {
    "headline": 18,   # 見出し文字数
    "subcopy": 30,    # 補足文字数
    "cta": 8,         # CTA文字数
}
```

### テンプレートレイアウト

`src/banner_specs.py`の`TEMPLATE_CONFIGS`を編集して、各テンプレートのフォントサイズ・配置を調整できます。

## トラブルシューティング

### Playwright エラー

```bash
playwright install chromium
```

### fal.ai APIエラー

- APIキーが正しく設定されているか確認
- fal.aiの利用上限を確認

### Google Drive/Sheets エラー

- `credentials.json`が配置されているか確認
- サービスアカウントに適切な権限があるか確認
- Drive/Sheetsがサービスアカウントと共有されているか確認

## エラー処理

- **LP取得失敗**: 403/404/タイムアウト時はrun_idとURLをログに記録して終了
- **AIエラー**: JSON生成失敗時は1回再試行
- **fal.ai失敗**: 同じ入力で1回再試行、失敗時は該当バナーのみ失敗扱いで続行
- **Drive/Sheets失敗**: ローカル保存は残り、後から手動で再アップロード可能

## ライセンス

社内ツールとして使用

## サポート

問題が発生した場合は、ログファイルとエラーメッセージを確認してください。
