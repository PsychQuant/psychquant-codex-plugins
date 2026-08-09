---
name: batch-ocr-resume
description: "重跑最近一次 batch-ocr session 的 permanent_failures (尚未成功的 PDF) Use when the user asks for batch-ocr-resume or needs this workflow's documented capabilities."
---

# /batch-ocr-resume

重跑最近一次 batch-ocr session 的 permanent_failures。

## 使用方式

```
/batch-ocr-resume                # 自動找最近 session
/batch-ocr-resume 20260507-1430  # 指定 session-id
```

執行 script:

```bash
"$PLUGIN_ROOT/scripts/batch-ocr.sh" --resume $ARGUMENTS
```

## 行為

- 找 `.batch-ocr/<session>/permanent_failures.log`
- 對每個失敗 PDF 重跑 Phase 1 / 2 / 3 (skip 已成功的 page)
- 結果寫入新的 `.batch-ocr/<new-session>/log`
