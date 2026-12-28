---
title: "{{ .Name }}"
date: {{ .Date }}

# 一兩句話:做什麼用。分區頁與首頁都用這一段。
description:

# 原始碼
repo:

# ---- 打開就能用的網頁:填 open(網址),並放一張畫面截圖(橫式)到這個目錄 ----
# open 有填 → 放在上半部的大視窗;沒填 → 放在「架在自己的機器上」
open:
# 按鈕上的字,沒寫就是「打開來用」
open_label:

# ---- 要自己架的:填 flow 與 install ----
# 三格:放進什麼、這個工具、得到什麼。例:  [影片檔, my-tool, 逐字稿]
flow: []
# 安裝指令,多行的寫法(每一行縮排兩格):
#   install: |
#     git clone https://github.com/…
#     docker compose up -d
install:

# 替截圖寫說明,給螢幕閱讀器用。例:  01-screen.png: 首頁的畫面
alt: {}

# 想固定排在最前面就寫 weight: 1;不寫就照日期,新的在前。

# 寫完改成 false 才會上線
draft: true
---
