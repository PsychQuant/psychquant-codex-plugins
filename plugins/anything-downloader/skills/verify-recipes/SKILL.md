---
name: verify-recipes
description: "盤點下載配方語料庫的新鮮度 —— 列出哪些配方超過 refresh.check_every 沒被驗證過、 哪些標記為 broken 待修、哪些需要人工驗證。當使用者想知道語料庫健康狀況、或準備做 一輪維護時使用。觸發語句：「配方過期了嗎」「檢查語料庫」「哪些下載配方要更新」 「verify recipes」「語料庫盤點」。 本 skill 只點名不重跑下載 —— 驗證一筆配方要真的抓一次檔案，成本由使用者決定何時付。 Use when the user asks for verify-recipes or needs this workflow's documented capabilities."
---

# verify-recipes

## 這個 skill 刻意不做的事

**不自動重跑下載。**

理由：驗證一筆下載配方的唯一方法就是真的下載一次。Zoom 那筆要抓 82 MB。對整個語料庫
跑自動驗證，代價是每次都把所有站台的大檔重抓一遍 —— 這既不合理，也會讓站方看到莫名的
流量。

所以本 skill 只負責**點名**，實際驗證由使用者在需要時透過 `download-from` 順手完成。

## 為什麼這樣仍然夠用

語料庫**在正常使用中自我驗證**：`download-from` 每次成功下載都會更新
`snapshot.last_verified_at`。常用的配方會持續保鮮，不需要外力。

真正需要點名的是**冷門配方** —— 半年沒人用、可能早就壞了卻沒人知道。這正是本 skill
的目標。

> 這是下載領域比一般文件語料庫好拿的位置。文件須知沒有即時地面真相，只能靠定期重抓
> 比對 hash；下載有 —— 檔案要嘛是合法容器、要嘛是錯誤頁。

## 用法

```bash
python3 scripts/verify_recipes.py            # 全部
python3 scripts/verify_recipes.py --stale    # 只列過期的
```

## 輸出的四種狀態

| 狀態 | 意義 | 建議動作 |
|---|---|---|
| `FRESH` | `last_verified_at` 在 `refresh.check_every` 之內 | 無 |
| `STALE` | 超過 `check_every` 沒驗過 | 下次要用時留意；或主動跑一次 `download-from` |
| `BROKEN` | `status: broken`，已知失效未修 | 跑 `add-download-recipe` 重新探測 |
| `UNAVAILABLE` | `status: not_available`，站方不開放 | **不要重試。** 這是已完成的調查結果，不是待辦 |

最後一列是重點：`UNAVAILABLE` 出現在清單上不代表有事要做。把它當待辦去重試，既浪費
也對站方無禮 —— 這正是 `broken` 與 `not_available` 必須分開的原因。

## 讀 STALE 的正確方式

**STALE 不等於壞掉。** 它只代表「沒人最近確認過」。一筆兩年沒動的 YouTube 字幕配方
很可能完全正常，只是沒人去抓字幕。

不要因為 STALE 就去重寫配方。正確反應是：下次真的要用那一站時多留意驗證結果，或者
主動跑一次 `download-from` 把 `last_verified_at` 更新掉。

## 搬遷來的記錄

`notes` 註明「取最後編輯日、非實跑驗證日」的記錄，其 `last_verified_at` 是**上界**
而非事實。這類記錄第一次被實際使用時，會由 `download-from` 寫入真正的驗證日期
（`verified_by: download`），屆時才算有了地面真相。

在那之前，把它們的新鮮度當成「未知」而不是「已驗證」。
