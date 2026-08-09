---
name: compare
description: "把本地 OCR 引擎與 cloud 參照(Claude/OpenAI/Gemini vision)在同一頁面上並排,回報 token recall(具名公式,非 ground truth)。當使用者說「這個引擎準不準」「跟 Claude 比一下 OCR 品質」「本地跟雲端差多少」時使用。需要對應的 API key env;文件會離開本機——執行前先跟使用者確認這點。 Use when the user asks for compare or needs this workflow's documented capabilities."
---

# compare — 本地引擎 vs cloud 參照

**執行前必說**:cloud 參照會把文件頁面送到第三方 API(文件離機)。使用者沒明確同意前不要跑。

## 流程

1. 確認:輸入檔、要比的本地引擎(`--engine`)、cloud 參照(`--vs cloud.claude`,預設)。
2. 確認對應 key 已設(`ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY`),沒設就請使用者 export。
3. 跑:`bestocr compare <input> --engine <local> [--vs cloud.claude] [--doc-type ...] [--pages 1-3] [--out DIR]`
4. 回報兩側耗時、`quality.token_recall_vs_cloud@v1` 數值、兩份輸出檔路徑。
5. compare 會把本地側寫進 runlog(quality stat 附在該筆上)並印出 run id。
   若使用者想把這次比較記進證據,接 `/bestocr:evidence-ingest <run-id>`
   ——會同時升級 speed + quality 兩個 row(仍是人工閘門,不自動)。

## 路徑安全

- compare 無對應 MCP tool(純 CLI)。組指令時,危險在**把 raw 檔名直接
  內插進會被 shell 解析的 command 字串**——內插的 `$( )`/反引號/`"` 會被
  執行或破壞語法;安全作法是經變數傳遞(`"$input"` 的展開不會再觸發
  command substitution)。
- 檔名以 `-` 開頭時用絕對路徑(或 CLI 支援的 `--`);無法安全傳遞就先改名。

## 誠實邊界(必轉述)

- 這個指標的參照是**另一個模型的輸出**,不是 ground truth——**不可**與 `word_recall`(pdftotext/ABBYY 參照)混用或比較(evidence schema 硬規則)。
- 數值低可能是本地引擎差,也可能是 cloud 參照自己錯——需要人工抽查兩份輸出。
