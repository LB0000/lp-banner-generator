# API コスト計算

LP Banner Generator の API 使用コストの詳細です。

## API 呼び出し回数

### 1回のrunでの内訳

#### fal.ai（画像生成）

| 処理 | 回数 | 備考 |
|------|------|------|
| 1080×1080 背景生成 | 20回 | 固定（コンセプト2 × テンプレ10） |
| 縦長背景生成（9:16） | S回 | S = 選択枚数 |
| 縦長背景生成（4:5） | S回 | S = 選択枚数 |

**合計**: `20 + (S × 選択サイズ数)` 回

例:
- 初回のみ: 20回
- 7枚を両サイズで縦長展開: 20 + (7 × 2) = **34回**
- 3枚を9:16のみで縦長展開: 20 + (3 × 1) = **23回**

#### OpenAI（テキスト生成）

| 処理 | 回数 | トークン概算 |
|------|------|-------------|
| コンセプト生成 | 1回 | 〜2,000 tokens |
| コンセプト評価 | 1回 | 〜1,500 tokens |
| コピー校正（見出し） | 2回 | 〜200 tokens/回 |
| コピー校正（補足） | 2回 | 〜300 tokens/回 |
| コピー校正（CTA） | 2回 | 〜150 tokens/回 |
| バナー評価（Vision） | 20回 | 〜500 tokens/回 |

**合計**:
- テキスト生成: 〜5,300 tokens
- Vision評価: 〜10,000 tokens
- **総計**: 〜15,300 tokens

## コスト概算（2026年1月時点）

### fal.ai Nano Banana Pro

公式料金ページ: https://fal.ai/pricing

- 2K解像度: 約 $0.003-0.005/画像
- 20回生成: $0.06-0.10
- 縦長14回（7枚×2）: $0.042-0.07
- **合計（20+14回）**: 約 **$0.10-0.17 / run**

### OpenAI GPT-4o

- Input: $2.50 / 1M tokens
- Output: $10.00 / 1M tokens
- Vision: $7.50 / 1M tokens

概算（1 run）:
- テキスト: 〜15,300 tokens → $0.05-0.15
- **合計**: 約 **$0.05-0.15 / run**

## 総コスト

**1回のrun（初回20枚 + 縦長7枚×2）:**
- fal.ai: $0.10-0.17
- OpenAI: $0.05-0.15
- **合計: 約 $0.15-0.32**

**月間100 run想定:**
- 約 $15-32 / 月

## コスト最適化のヒント

### 1. 縦長生成を選択的に

- 必要なサイズのみ生成（9:16か4:5のどちらか）
- 高評価のバナーのみを縦長展開

### 2. コンセプト数を調整

- コンセプト候補数を減らす（6 → 4）
- 最終コンセプト数を1にする（20枚 → 10枚）

### 3. 解像度を調整

- fal.ai の resolution を 2K → 1K に変更
- ただし品質は低下する

### 4. 評価を選択的に

- 全バナーを評価せず、上位10枚のみ評価
- または評価をスキップして手動選択

## 注意事項

- 料金は変動する可能性があります
- 再試行時は追加コストが発生します
- APIの無料枠・クレジット残高を確認してください

## コスト試算ツール

```python
def estimate_cost(num_runs: int, selected_per_run: int = 7, sizes: int = 2):
    """
    コスト試算

    Args:
        num_runs: run回数
        selected_per_run: run毎の縦長選択枚数
        sizes: 縦長サイズ数（1 or 2）
    """
    # fal.ai
    fal_per_run = 20 + (selected_per_run * sizes)
    fal_cost = fal_per_run * 0.004 * num_runs

    # OpenAI
    openai_cost = 0.10 * num_runs

    total = fal_cost + openai_cost

    print(f"想定run数: {num_runs}")
    print(f"fal.ai: {fal_per_run}回/run × ${0.004} × {num_runs}runs = ${fal_cost:.2f}")
    print(f"OpenAI: ${0.10}/run × {num_runs}runs = ${openai_cost:.2f}")
    print(f"合計: ${total:.2f}")

# 例
estimate_cost(100, 7, 2)  # 100 runs, 7枚選択, 2サイズ
```

出力例:
```
想定run数: 100
fal.ai: 34回/run × $0.004 × 100runs = $13.60
OpenAI: $0.10/run × 100runs = $10.00
合計: $23.60
```
