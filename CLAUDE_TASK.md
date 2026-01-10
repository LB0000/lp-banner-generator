# Claude Code タスク: 統合型バナー生成への切り替え

## 目的

現在の「背景生成 → テキストオーバーレイ」方式から、
**Nano Banana Pro (gemini-2.5-flash-image) で完成バナーを一括生成**する方式に変更する。

---

## 現在の問題

![現在の出力](current_output.jpg)

- テキストが背景に「乗っているだけ」でフラット
- デザインとしての統一感がない
- プロの広告バナーに見えない

---

## 変更方針

### Before（分離型）
```
text_ai.py → テキスト生成
image_client.py → 背景のみ生成
renderer.py → HTMLでテキスト合成
```

### After（統合型）
```
text_ai.py → バナー全体のプロンプト生成
image_client.py → 完成バナーを直接生成（テキスト込み）
renderer.py → 不要（削除または簡略化）
```

---

## 実装手順

### Step 1: image_client.py の修正
`generate_banner()` メソッドを追加：

```python
def generate_banner(
    self,
    headline: str,
    subcopy: str,
    cta: str,
    design_hint: str,
    aspect_ratio: str = "1:1"
) -> str:
    """
    完成バナーを直接生成
    
    プロンプト例:
    "広告バナーを生成してください。
    見出し: {headline}
    サブコピー: {subcopy}
    CTAボタン: {cta}
    デザイン: {design_hint}
    
    要件:
    - プロフェッショナルな広告デザイン
    - テキストが背景と調和
    - 視覚的階層（見出し > サブコピー > CTA）
    - 日本語テキストを正確に表示"
    """
```

### Step 2: app.py のワークフロー修正
- `generate_background()` → `generate_banner()` に変更
- `render_banner()` の呼び出しを削除

### Step 3: テスト
- 10枚生成して品質確認
- 日本語が正しく表示されるか確認

---

## 注意点

1. **日本語テキスト**: AIが日本語を正しく生成できない場合は分離型に戻す
2. **文字数制限**: プロンプトで明示的に指示
3. **フォールバック**: 失敗時は現在の方式にフォールバック

---

## 期待する成果

- テキストと背景が調和したプロフェッショナルなバナー
- 処理の簡素化
- API呼び出し回数の削減
