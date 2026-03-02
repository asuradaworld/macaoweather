---
name: macaoweather
description: 查詢澳門即時天氣資訊。獲取當前天氣狀況、溫度、濕度和天氣描述。
argument-hint: [--debug]
disable-model-invocation: false
allowed-tools: Bash
---

查詢澳門即時天氣資訊

## Usage

```
/macaoweather [--debug]
```

## Arguments

- `--debug` - 顯示 API 原始資料

## Handler

執行 `python scripts/macaoweather.py [--debug]` 顯示澳門即時天氣資訊