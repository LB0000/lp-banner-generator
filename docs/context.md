# LP Banner Generator - プロジェクトコンテキスト

## プロジェクトの目的

LPのURLを入力するだけで、AIが自動的に広告バナーを10枚生成するツール。
- **主な価値**: LP解析 → コピー生成 → デザイン → 評価まで完全自動化
- **ターゲットユーザー**: マーケター、デザイナー、LP運営者
- **デプロイ環境**: Streamlit Cloud（自動デプロイ）

## 触ってはいけない部分

### 1. コアアーキテクチャ（変更禁止）
- **src/schema.py**: データモデル（LPData, Concept, BannerSpec）
  - 既存フィールドの型変更は破壊的
  - 新規フィールド追加はOK（Optional推奨）

### 2. 安定稼働中のモジュール（慎重に扱う）
- **src/renderer.py**: バナー描画エンジン
  - Pillow依存、座標計算ロジック
  - 変更時は必ず全テンプレートで動作確認

- **src/storage.py**: Google Drive/Sheets連携
  - credentials.jsonへの依存あり
  - 認証フロー変更は影響大

### 3. 環境変数（GEMINI_API_KEY必須）
- **GEMINI_API_KEY**: すべてのAI機能で使用
- **OPENAI_API_KEY**: オプション（フォールバック）
- FAL_KEYは削除済み（fal.ai完全撤廃）

## 設計の前提

### AI構成（2026年1月時点・最新）
```
テキスト生成:  gemini-2.5-pro （最強安定版）
画像生成:      gemini-3-pro-image-preview （Nano Banana Pro、2K対応）
画像評価:      gemini-2.5-pro （Vision）
LP Vision:     gemini-2.5-pro （スクリーンショット解析）
LP Semantic:   gemini-2.5-pro （コンテンツ分析）
SDK:           google-genai >= 1.57.0
```

### バナー生成フロー
1. **LP取得** (scraper.py)
   - Playwright でスクリーンショット + HTML取得
   - AI Vision分析（brand_colors, design_style, industry）
   - AI Semantic分析（lp_summary, target_persona, competitive_advantage）

2. **コンセプト生成** (text_ai.py)
   - LPDataから3候補生成
   - AI評価で1つ選定
   - headline/subcopy/cta/design_hintを出力

3. **背景画像生成** (image_client.py)
   - design_hintをプロンプトエンジニアリング強化
   - gemini-3-pro-image-preview で2K画像生成
   - aspect_ratio指定（1:1, 4:5, 9:16）

4. **バナー描画** (renderer.py)
   - 背景 + テキストレイヤー合成
   - 10種テンプレート（T01-T10）
   - フォント: Noto Sans CJK JP（日本語対応）

5. **評価（オプション）** (evaluator.py)
   - click_score, visual_score, message_score（各1-10点）

### データフロー原則
- **不変性**: LPData, Concept は一度生成したら変更しない
- **冪等性**: 同じURLなら（AI変動除き）同じ結果
- **トレーサビリティ**: assets/runs/{run_id}/ 以下に全データ保存

## 判断ルール

### モデル選択
- **テキスト生成**: 常にgemini-2.5-pro（品質最優先）
- **画像生成**: gemini-3-pro-image-preview（プレビュー版だが最高品質）
- **画像評価**: gemini-2.5-pro（Vision機能使用）

### エラーハンドリング
1. **AI生成失敗時**: リトライ（max_retries=1）
2. **リトライ後も失敗**: デフォルト値で継続（ユーザー通知）
3. **致命的エラー**: 例外をraiseしてUI層で捕捉

### パフォーマンス
- **並列化不可**: Gemini API は順次実行（rate limit考慮）
- **画像サイズ**: 初回1:1（1080x1080）、縦長は拡張時のみ
- **キャッシュ**: なし（毎回新規生成が前提）

### コスト管理
- **1 run**: テキスト2-3回 + 画像10-12回（縦長含む）
- **目標**: OpenAI + fal.ai比で60-70%削減
- **実績**: Gemini完全移行で$0.07-0.09/run

## 現在の既知の問題

### 1. design_hint生成の不安定性
- **症状**: 禁止要素（お金、顔写真）が生成されることがある
- **対策**: text_ai.pyのプロンプトに詳細ガイドライン追加済み
- **監視**: 今後のrun結果をモニタリング

### 2. 縦長拡張時の背景一貫性
- **症状**: 1:1と9:16で背景デザインが異なることがある
- **原因**: create_vertical_expansion_promptの抽出ロジック
- **現状**: 許容範囲内（同スタイル保持は確認済み）

### 3. AI分析機能の安定性
- **vision_analyzer.py**: 初期化失敗時はuse_ai_analysis=Falseに自動フォールバック
- **semantic_analyzer.py**: 同上
- **影響**: 基本機能（バナー生成）には影響なし

## 最近の主要変更（2026-01-10）

### SDK移行（Breaking Change）
- google-generativeai → google-genai (v1.57.0)
- Client-based パターンに変更
- 全モジュール（text_ai, image_client, evaluator, vision_analyzer, semantic_analyzer）更新済み

### クリーンアップ
- fal.ai完全撤廃（image_client.pyに統合）
- FalClient後方互換性エイリアス削除
- FAL_KEY環境変数削除

### 機能追加
- AI Vision分析（brand_colors, design_style, industry）
- AI Semantic分析（lp_summary, target_persona, competitive_advantage）
- バナープレビュー拡大機能
- 評価オプション化
- 生成パラメータプリセット

## 運用ルール

### Git運用
- **main直push**: OK（個人開発）
- **コミット粒度**: 機能単位（1機能1コミット）
- **コミットメッセージ**: Conventional Commits推奨
- **Co-Authored-By**: Claude Sonnet 4.5 <noreply@anthropic.com>

### Streamlit Cloud連携
- **自動デプロイ**: git push後に自動実行
- **Secrets管理**: GEMINI_API_KEY必須
- **ログ確認**: "Manage app" → Logs

### ローカル開発
```bash
# 初回セットアップ
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# 起動
streamlit run app.py
```

## 参考ドキュメント

- **Gemini API**: https://ai.google.dev/gemini-api/docs
- **google-genai SDK**: https://googleapis.github.io/python-genai/
- **Streamlit**: https://docs.streamlit.io/
- **Playwright**: https://playwright.dev/python/

## 更新履歴

- 2026-01-10: context.md作成、SDK v1.57.0移行完了
