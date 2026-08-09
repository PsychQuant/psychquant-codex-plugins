---
name: akashic-bootstrap-workspace
description: 把資料補進 Akashic workspace：從人名、citekey、DOI、匯出檔或混合參照盤點現況、查外部來源、驗證並補齊 person／work 實體、作者歸戶與書目欄位。當使用者要求補資料、找作者著作、補 DOI、匯入 xlsx／CSV／BibTeX、建立人物實體、補完 CV，或查作者合作關係時使用。
---

# 把資料補進 Akashic library

給任何指向實體的東西——人名、citekey、DOI、一份匯出檔、一批混雜的參照——找出 store 裡已有什麼、外部查得到什麼，驗證後補齊。

**不要求使用者預先分類。** 「這是 person 還是 work」是看內容就能判斷的事；把它外包給使用者只會讓人卡在自己不該回答的問題上。

## 為什麼需要紀律

補資料看起來是「呼叫 API、寫檔」，但 store 是 canonical——寫進去的錯誤沒有上游可以對照修正。實測踩過的三類坑：

- **外部 API 會回傳「像但不是」的記錄。** 用標題查 Crossref，同一篇論文的 preprint 版相似度可以是 1.00，比期刊版還高。單一訊號不足以判定。
- **兩個寫入者會產生兩種形狀。** 改完不驗，同一份資料就會出現多種位元組表示，而下次任何正規寫入會靜默重排——產生看起來像資料變更、實際只是排版的 diff（upstream issue #69）。
- **create-only 的工具不會告訴你它不能更新。** `akashic_create_entry` 與 `akashic_add_person` 對已存在的目標直接拒寫；把「更新既有記錄」誤當成「重建」會遺失欄位。

所以本 skill 的骨架是：**先看 store → 再查外部 → 驗證 → 乾跑 → 才寫**。

## Workflow

### 0. 認出手上是什麼

看內容，不要問使用者。判準：

| 看到 | 通常是 |
|---|---|
| 人名、ORCID iD、個人網站 URL、名冊頁 | person |
| 標題、DOI、citekey、期刊名、BibTeX、WoS/Scopus 匯出 | work |
| 機構名、`Academia Sinica` 之類 | organization——但**先停**，見下方紀律 |
| xlsx / CSV 匯出檔 | 兩者都有；讀 header 決定哪些欄對應哪種 |

一份匯出檔通常同時帶著 work（每列一篇）與 person（作者欄）。兩條路徑都要走，順序是 **work 先、person 後**——因為作者是誰要看論文才知道。

### 1. 先看 store 已經有什麼

補之前先查，否則會重複建立或誤判缺漏。

```
akashic_search(query: …)              # 標題 / 關鍵字
akashic_get_entry(citekey: …)         # 單筆完整內容（含已有哪些 fields）
akashic_person(name: "cheng")         # 模糊姓名 → 候選
akashic_person(key: "cheng-che")      # 確定的人 → 著作 + 合著者
```

`akashic_person(name:)` 會回兩種候選：

- `person_key` 候選＝已解析的人物實體
- `literal` 候選＝尚未歸戶的裸字串作者

**候選永遠交給使用者挑，絕不自動選第一個。** 同名不同人在人物庫還沒記錄第二個人時，歧義偵測不會觸發——那正是自動選定會出錯而且看起來沒出錯的情境。

限定 library 視角：`akashic_person(key: …, library: "sinica")`。未指定＝全集。

查無此人（`notFound`）**不等於**資料庫壞了——很可能那個人存在但還是未歸戶的 literal。退一步用 `name:` 模糊查再看一次。

拿到 citekey 之後可以往外走：

```
akashic_relations(citekey: …, kind: "cites" / "cited-by" / "same-author" / …)
akashic_graph(focus: …, depth: …)     # 鄰域圖，person 節點會出現
```

追關係本身不是補完，但它常常**告訴你還缺什麼**——例如某人的合著者裡有一半沒有 `person_key`，那就是下一批要建的實體。

### 2. 外部查詢

依實體種類讀對應的來源指南——它們的可用來源、覆蓋率、與各自的陷阱完全不同：

- **work** → [`references/work-sources.md`](references/work-sources.md)（DOI、卷期頁、作者機構）
- **person** → [`references/person-sources.md`](references/person-sources.md)（ORCID、個人網站、名冊、著作清單）

兩份都記錄了實測的覆蓋率數字與失敗模式，動手前讀對應那份。

### 3. 驗證：要求多個獨立訊號合取

**相似度高不等於是同一個東西。** 判定一筆外部記錄對應到手上的實體時，要求數個**互相獨立**的訊號同時成立，而不是把一個訊號的門檻調高。

work 的例子（實測有效）：

```
標題相似度 ≥ 0.92   且   期刊名相似度 ≥ 0.75   且   年份差 ≤ 1   且   type == journal-article
```

四個訊號來自不同欄位，一筆 preprint 可以在第一項拿滿分，但過不了後三項。單獨把標題門檻拉到 0.99 則會同時漏掉真命中（標題常有大小寫、破折號、更正註記的差異）。

**寫入前做反向驗證。** 拿到 DOI 之後，用那個 DOI 回查一次，比對回來的標題／期刊／年份是否對得上手上的記錄。這一步會抓到「查詢階段選錯候選」——與查詢階段用的是相反方向的操作，所以錯誤不會一致地重複。

不確定就標為待人工判定，不要猜。**一筆錯的 DOI 比一個缺的 DOI 糟得多**：缺的看得見，錯的看不見。

### 4. 乾跑報告

乾跑**一定要做**，但「做給誰看」取決於**這次寫入裡有沒有使用者該過目的判斷**：

| 這次要寫的值是怎麼來的 | 乾跑做給誰看 |
|---|---|
| **查出來的**——給定輸入只有一個正確答案（記錄已有 DOI，用它查 PMID；已知 DOI，用它取卷期頁） | **做給自己看**。確認 diff 只有預期的改動，然後寫 |
| **挑出來的**——你得從多個候選裡選一個（用標題比對出 DOI、決定 citekey、判定兩個名字是不是同一人、建立新記錄） | **停下來給使用者看**。等明確同意才寫 |

判準不是「幾筆」，也不是「使用者有沒有指名」——是**答案唯一還是多選一**。

「這三篇加進 akashic」看起來範圍很明確（就三篇），但每一篇的 DOI 都得從 Crossref 候選裡**挑**，而那裡住著 preprint、審稿報告 DOI、同前綴的會議摘要（見 `references/work-sources.md`）。citekey 與日期也是你決定的。實測：同一句指令跑三次，同一篇論文產生了三種不同的 citekey 與日期——**那正是使用者該過目的東西，而且事後沒人分辨得出哪個對**。

反過來，「`X` 這筆補上 PMID」的答案由記錄既有的 DOI 決定性推出，沒有可挑的餘地——再要一輪同意是官僚。

**建立任何新實體一律屬於「挑出來的」**，因為 citekey、日期、作者拆分都是判斷。

不確定屬於哪一類，就當作有判斷，停下來。

有判斷時的清單：

```
## 會寫入的內容（乾跑）

### work 欄位補完（97 筆）
  huang2026aipowered   + doi=10.2196/81105  volume=14  pages=e81105  pmid=42275401
  …

### 新建 person（745 筆）
  lin-mao-hsin        ← "Lin, Mao-Hsin"        出現 3 次
  …

### 作者歸戶（1021 個作者槽）
  zeng2026ambient[3]  「Liu, Po-Chen」 → liu-po-chen（alias 完全命中）
  …

### 待人工判定（3 筆）
  wei2025clinical     標題相似度僅 0.51，最佳候選是另一篇論文——未採用
  …

要寫入請說「apply」。
```

報告要讓人能**只看它就發現錯誤**，所以每一列都要帶上判定依據（命中方式、相似度、來源），不能只列結果。

### 5. 寫入

使用者明確同意後才寫。寫入的機制與安全網見 [`references/writing-to-the-store.md`](references/writing-to-the-store.md)——那份記錄了哪些操作有正規入口、哪些沒有、以及沒有時的正確繞法。

**動手前先確認 store 有退路**（`git status` 乾淨，或先 commit）。批次寫入沒有內建的復原。

## 紀律

**寧可分割，絕不合併。** 名字變體建成兩筆記錄是可逆的（事後加 alias 即可）；錯誤合併把兩個人的著作永久混在一起且無法還原。實測 745 筆新建裡只出現 1 次分割，代價很低。

**organization 先停。** 機構的建模有未決問題——同一機構的多種寫法要不要正規化、時間點如何表達（見 upstream issue #63、#70）。在那些問題有答案之前，機構資料**存成 source 而不建實體**，不要用本 skill 順手建 org。

**取得的原始資料存成 source。** 外部查來的東西（API 回應、機構字串、著作清單）以內容定址存進 `sources/`，附上 provenance：來源、查詢方式、取得日期。這樣「這個欄位憑什麼是這個值」之後查得到。注意 `sources/` 通常被 gitignore 擋住（只留 local），確認過再存。

**保證或檢查，二擇一，不得都無。** store 的不變式是「同一份資料只有一種位元組形式」。守住它有兩條路：走編碼器（形狀由建構保證），或直接改檔後做 round-trip 驗（decode → encode → 比對位元組）。**目前兩者代價相同**——驗證也得寫一次性程式——所以「直接改比較省事」這條路還不存在，預設走編碼器。記錄帶你不認得的欄位時**只能**走編碼器。細節見 `references/writing-to-the-store.md`。

**批次操作要能限定範圍。** 「補完這 100 篇的作者」與「補完全 store 的作者」差兩個量級。動手前確認範圍，並確認你用的工具真的支援那個範圍——有些 CLI 是全 store 掃描、沒有範圍旗標。

## 常見情境

| 使用者說 | 路徑 |
|---|---|
| 「找某位作者的所有文章」 | 步驟 1 就結束——`akashic_person`，不需要寫入 |
| 「這個人跟誰合作過」 | 同上，看 `co_authors`；無 `person_key` 者＝尚未歸戶的 literal |
| 「這批論文缺 DOI」 | 1 → 2（work-sources）→ 3 → 4 → 5 |
| 「把這份 xlsx 匯入」 | 讀 header → work 先進 → 再建 person → 再歸戶 |
| 「補完某人的學術 CV」 | 1 → 2（person-sources）→ 3 → 4 → 5 |
| 「這些作者都建成實體」 | 注意範圍與門檻；見 `references/writing-to-the-store.md` |
