# Claude Code タスク: バナー生成システムの包括的診断

## 現在の出力結果

以下の画像が生成されました。問題点を分析してください：

![現在の出力](current_output.jpg)

**確認できる状態**:
- 日本語テキストは表示されている
- 背景は抽象的なグラデーション
- CTAボタンがある

**改善が必要な点を分析してください**

---

## 調査すべきポイント

### 1. デザイン品質
- 背景がシンプルすぎないか
- text_ai.py の design_hint が反映されているか
- 業界・ターゲットに合った色使いか

### 2. テンプレート
- src/banner_specs.py のテンプレート設定
- src/renderer.py のHTML生成

### 3. 画像生成
- src/image_client.py のプロンプト
- 生成された背景の多様性

---

## システムフロー

```
1. scrape_lp() → LPData
2. TextAI.generate_concepts() → Concepts (with design_hint)
3. generate_banner_specs() → BannerSpec (with bg_prompt)
4. ImageClient.generate_background() → 背景画像
5. render_banner() → 最終バナー PNG
```

---

## 期待する出力

広告バナーとして使用可能なクオリティ

実際のバナー画像は `runs/` ディレクトリ内にあります。
```bash
ls runs/*/banners/
```
