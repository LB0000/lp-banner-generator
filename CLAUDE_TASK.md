# Claude Code タスク: バナー生成システムの包括的診断

## 現状の問題

生成されたバナーが「広告バナーとして使用できない」状態：
- テキストが文字化け（□□□）
- 背景が単調で広告らしくない
- 全体的にクオリティが低い

---

## 診断手順

### Step 1: システム全体のフローを確認
```bash
cat app.py | head -200
```

### Step 2: バナー合成コードを特定
```bash
grep -rn "draw\|ImageDraw\|paste\|composite" src/
```

### Step 3: テンプレート設定を確認
```bash
cat src/banner_specs.py
```

### Step 4: 画像生成プロンプトを確認
```bash
grep -A 20 "generate_background\|generate_content" src/image_client.py
```

---

## 確認すべきファイル

1. **app.py** - メインフロー
2. **src/banner_specs.py** - テンプレート定義
3. **src/image_client.py** - 画像生成
4. **src/text_ai.py** - コンセプト生成
5. **src/composer.py** - バナー合成（存在する場合）

---

## 修正優先順位

1. **フォント**: 日本語フォント（Noto Sans JP）を導入
2. **合成ロジック**: テキスト描画コードを修正
3. **画像生成**: プロンプトが正しく渡されているか確認
4. **テンプレート**: レイアウト設定の検証

---

## 期待する出力

- 日本語テキストが正しく表示される
- 見出し、サブコピー、CTAが読める
- 背景がコンセプトごとに異なる
- 広告バナーとして使用可能なクオリティ
