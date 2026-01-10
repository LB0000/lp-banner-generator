# Gemini API 設定ガイド

LP Banner GeneratorでGemini APIを使用する方法です。

## ✨ Gemini を使うメリット

### コスト削減
- **OpenAI GPT-4o**: $0.10/run
- **Gemini 2.0 Flash**: $0.02-0.05/run
- **削減率**: 50-80% 🎉

### 日本語精度
- Geminiは日本語に強い
- より自然なコピー生成が期待できる

### 現在の構成（2026年1月最新・最高性能）
- **テキスト生成**: Gemini 2.5 Pro（最も強力な安定版モデル）
- **画像生成**: Gemini 3 Pro Image Preview (Nano Banana Pro) - 2K解像度対応
- **画像評価**: Gemini 2.5 Pro Vision

**すべてGemini APIで完結！** fal.aiなどの外部サービスは不要です。

## 🔑 Gemini APIキーの取得

### 1. Google AI Studioにアクセス
https://makersuite.google.com/app/apikey

### 2. APIキーを作成
1. 「Get API key」をクリック
2. 「Create API key」を選択
3. プロジェクトを選択（または新規作成）
4. APIキーをコピー（`AIza...`で始まる文字列）

## ⚙️ 設定方法

### Streamlit Cloudの場合

1. **Streamlit Cloudダッシュボード**にアクセス
   - https://share.streamlit.io/
   - アプリを選択 → Settings → Secrets

2. **Secretsを編集**

**Gemini APIキーのみ必要:**
```toml
# Gemini API（テキスト生成・画像生成・評価すべて）
GEMINI_API_KEY = "AIza..."
```

**オプション: OpenAIをフォールバックとして残す場合**
```toml
# Gemini API（優先）
GEMINI_API_KEY = "AIza..."

# OpenAI API（フォールバック - オプション）
OPENAI_API_KEY = "sk-..."
```

3. **保存して再起動**
   - 自動的にアプリが再起動されます

### ローカル実行の場合

`.env`ファイルを編集:

```env
# Gemini API（これだけでOK）
GEMINI_API_KEY=AIza...

# OpenAI（オプション・フォールバック用）
# OPENAI_API_KEY=sk-...
```

## 🤖 自動検出の仕組み

アプリは以下の優先順位でAPIを選択します:

### すべての機能（テキスト生成・画像生成・評価）
1. `GEMINI_API_KEY` が設定されている → **Gemini使用**
2. `OPENAI_API_KEY` のみ設定 → **OpenAI使用**（テキストと評価のみ）
3. どちらも未設定 → **エラー**

**画像生成はGemini Nano Banana Proを使用** - 外部サービス不要！

## 📊 使用状況の確認

アプリ起動時のログで確認できます:

```
TextAI initialized with model: gemini-2.5-pro
ImageClient initialized with gemini-3-pro-image-preview
BannerEvaluator initialized with provider: gemini, model: gemini-2.5-pro
```

## 💰 コスト比較

### 1 runあたりの概算コスト

| 構成 | テキスト | 画像評価 | 画像生成 | 合計 |
|------|---------|---------|---------|------|
| **OpenAI + fal.ai** | $0.05 | $0.05 | $0.08-0.15 | $0.18-0.25 |
| **Gemini完全移行** | $0.02 | $0.02 | $0.03-0.05 | $0.07-0.09 |
| **削減額** | -$0.03 | -$0.03 | -$0.05-0.10 | **-$0.11-0.16** |

### 月間100 run の場合
- OpenAI + fal.ai構成: $18-25/月
- Gemini完全移行: $7-9/月
- **削減: $11-16/月（60-70%削減）** 🎉

## 🔄 OpenAIに戻す方法

Geminiからnano OpenAIに戻したい場合:

### Streamlit Cloud
Secretsから`GEMINI_API_KEY`を削除し、`OPENAI_API_KEY`のみ残す

### ローカル
`.env`ファイルで`GEMINI_API_KEY`をコメントアウト

```env
# GEMINI_API_KEY=AIza...  # コメントアウト
OPENAI_API_KEY=sk-...
```

## 🐛 トラブルシューティング

### エラー: "google-generativeai not installed"

requirements.txtに追加されているか確認:
```bash
grep google-generativeai requirements.txt
```

なければ追加:
```bash
echo "google-generativeai>=0.8.0" >> requirements.txt
pip install -r requirements.txt
```

### エラー: "No API key found"

環境変数が正しく設定されているか確認:
- Streamlit Cloud: Secrets設定を確認
- ローカル: `.env`ファイルを確認

### Geminiのレート制限

無料枠の制限:
- 15 requests/分
- 1,500 requests/日

超過した場合は待つか、有料プランにアップグレード。

## 📚 参考リンク

- Google AI Studio: https://makersuite.google.com/
- Gemini API ドキュメント: https://ai.google.dev/docs
- 料金: https://ai.google.dev/pricing
- fal.ai: https://fal.ai/

## ✅ 推奨設定

**最もコスパが良い構成（Gemini完全移行）:**

```toml
# Streamlit Secrets
GEMINI_API_KEY = "AIza..."  # すべての機能
```

この構成で:
- ✅ コスト60-70%削減
- ✅ 日本語精度向上
- ✅ Gemini Nano Banana Pro で高品質な画像生成
- ✅ 外部サービス不要（APIキー1つで完結）
- ✅ 縦長拡張機能も維持
