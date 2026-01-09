# クイックスタートガイド

LP Banner Generatorを最速で試すための手順です。

## 最小構成（5分で起動）

### 1. セットアップスクリプトを実行

```bash
./setup.sh
```

または手動で:

```bash
pip3 install -r requirements.txt
playwright install chromium
cp .env.example .env
```

### 2. APIキーを設定

`.env`ファイルを編集:

```env
FAL_KEY=your_fal_key_here
OPENAI_API_KEY=your_openai_key_here
```

**APIキーの取得方法:**

- **fal.ai**: https://fal.ai/ でアカウント作成 → APIキー取得
- **OpenAI**: https://platform.openai.com/ でアカウント作成 → APIキー取得

### 3. アプリを起動

```bash
streamlit run app.py
```

ブラウザで `http://localhost:8501` が自動で開きます。

### 4. バナーを生成

1. サイドバーで実行者名を入力（例: 山田太郎）
2. LP URLを入力（例: https://example.com/lp）
3. 「生成開始」をクリック
4. 2-3分待つと20枚のバナーが表示されます

## トラブルシューティング

### モジュールが見つからない

```bash
pip3 install -r requirements.txt
```

### Playwrightエラー

```bash
playwright install chromium
```

### APIキーエラー

`.env`ファイルが正しく設定されているか確認:

```bash
cat .env
```

## 次のステップ

### 縦長バナーを作る

1. 新規生成タブで気に入ったバナーにチェック
2. 「縦長展開」タブへ移動
3. サイズを選択（9:16、4:5）
4. 「縦長バナーを生成」をクリック

### 設定をカスタマイズ

サイドバーの「高度な設定」で:
- コンセプト候補数を変更（デフォルト: 6）
- 最終コンセプト数を変更（デフォルト: 2）

### Google Drive/Sheets連携（オプション）

詳細は [README.md](README.md) の「Google Drive/Sheets設定」を参照。

## よくある質問

**Q: 生成に何分かかりますか？**
A: 通常2-3分です（LP取得30秒 + コンセプト生成30秒 + 背景生成20枚で60-90秒 + 描画・評価30秒）

**Q: 生成コストは？**
A: fal.ai APIコールが20回（初回）+ 選択枚数×2回（縦長）。OpenAI APIは軽量なテキスト生成のみ。

**Q: オフラインで使えますか？**
A: いいえ。fal.aiとOpenAI APIが必須です。

**Q: 日本語以外に対応していますか？**
A: V1は日本語専用です。プロンプトを変更すれば他言語も可能です。

**Q: 生成された画像はどこに保存されますか？**
A: `assets/runs/<run_id>/out/` に保存されます。

## サポート

問題が発生した場合は、以下を確認:
1. ターミナルのエラーメッセージ
2. `.env`ファイルの設定
3. APIキーの残高・上限

詳細は [README.md](README.md) を参照してください。
