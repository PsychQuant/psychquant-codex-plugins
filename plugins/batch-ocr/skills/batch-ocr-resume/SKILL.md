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

從目前使用者要求取得可選的 session-id，驗證它不含路徑分隔符號，再作為單一 argv 傳入；未提供時不要加入空白參數：

```bash
resume_args=(--resume)
SESSION_ID="" # 僅在目前使用者要求明確提供時填入
if [ -n "$SESSION_ID" ]; then
    resume_args+=("$SESSION_ID")
fi
"$PLUGIN_ROOT/scripts/batch-ocr.sh" "${resume_args[@]}"
```

## 行為

- 找 `.batch-ocr/<session>/permanent_failures.log`
- 對每個失敗 PDF 重跑 Phase 1 / 2 / 3 (skip 已成功的 page)
- 結果寫入新的 `.batch-ocr/<new-session>/log`
