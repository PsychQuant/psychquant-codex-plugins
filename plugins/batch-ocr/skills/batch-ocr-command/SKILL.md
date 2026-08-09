---
name: batch-ocr-command
description: "對整個目錄的 PDF 跑 OCR pipeline (split → parallel OCR → merge),idempotent + resume-able Use when the user asks for batch-ocr-command or needs this workflow's documented capabilities."
---

# /batch-ocr

對整個目錄的 PDF 跑 OCR pipeline,wrap macdoc CLI 加上 SSH tunnel 管理 + 並行 + idempotency。完整 workflow 見 `skills/batch-ocr/SKILL.md`。

## 使用方式

```
/batch-ocr /path/to/pdfs                          # 全部 default
/batch-ocr /path/to/pdfs --parallel 8             # 並行 8 路
/batch-ocr /path/to/pdfs --host localhost:11434   # 本地 Ollama 不走 SSH
/batch-ocr /path/to/pdfs --resume                 # 只跑失敗 / 缺 .md 的 .png
```

從目前使用者要求取得 PDF 目錄與選項，組成逐項 argv；不得把整段自然語言直接插入 shell。先將已驗證的路徑設為 `PDF_DIRECTORY`，再逐項加入使用者明確提供的旗標：

```bash
PDF_DIRECTORY="/path/from-current-user-request"
ocr_args=("$PDF_DIRECTORY")
# 例如使用者明確要求 8 路並行時：ocr_args+=(--parallel "8")
"$PLUGIN_ROOT/scripts/batch-ocr.sh" "${ocr_args[@]}"
```

完成後跑 `/batch-ocr-status` 看統計,或 `/batch-ocr-resume` 重試 permanent_failures。
