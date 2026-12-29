---
title: "{{ replace .Name "-" " " | title }}"
date: {{ .Date }}
# 網址的最後一段:/<分區>/<slug>/。發布之後就不要再改,改了舊連結會失效。
slug: {{ .Name }}
tags: []
# 文首要不要放目錄(取內文的 h2、h3)。短文可以改成 false。
toc: true

# 封面圖,assets/covers/ 底下的檔名,橫式 16:9(建議 1600×900)。沒寫時列表與社群預覽用 default.jpg，文章裡不放圖。
cover:

# 一句話,寫事實。會出現在搜尋結果、貼到社群時的預覽與 RSS 閱讀器裡;沒寫就取內文開頭的 160 個字。
description:

# 開頭卡片，排在封面上方，讓讀者先決定要不要讀。欄位照文章類型留或刪，寫法見 /posts/writing-guide/。
# 可以用的欄位：問題、收錄範圍、結論、適合誰、需要準備、先備文章。
card:
  問題:
  結論:
  適合誰:

# 讀完只記得一句話的話,是哪一句。會顯示在文末。(選填)
takeaway:

# 2 到 5 條結論,每一條單獨看都成立。會顯示在文首。(選填)
key_points: []

# true 的時候只有 make preview 看得到,不會出現在線上的站。
# 寫完改成 false 再 push 才會發布。注意:這個 repo 是公開的,草稿的原稿在 GitHub 上仍然看得到。
draft: true
---
