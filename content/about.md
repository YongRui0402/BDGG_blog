---
title: 關於
layout: about
description: BDGG 是誰、做過什麼、怎麼聯絡。
# 這一頁不是文章：不必寫 date，也不要寫 tags、toc、key_points、takeaway。
# 它掛在選單上，所以不能是草稿 —— 內容要改就直接改，改完 push。
draft: false

hello: 我是 BDGG
intro: 這個站放我做的 3D 列印、工具與 skill，還有技術、學習與生活的筆記。

email: yangyongrui0402@gmail.com

# 工作技能，一項一塊。link 是「看得到成果的地方」（選填）：站內寫 /tools 這樣的路徑，站外寫完整網址。
# color 借用分區的顏色：prints 綠、tools 藍紫、posts 灰（淺色是橘）、skills 藍（淺色是黃）
skills:
  - name: 系統與維運
    items: [Linux, Docker, 反向代理, DNS, 備份]
    link: /tools
    link_text: 看自架的工具
    color: tools
  - name: CI/CD
    items: [GitLab CI, GitHub Actions]
    link: https://github.com/YongRui0402/BDGG_blog/blob/main/.github/workflows/deploy.yml
    link_text: 看這個站的部署設定
    color: posts
  - name: AI 輔助開發
    items: [Claude Code, 把開發流程寫成可重複使用的 skill]
    link: /skills
    link_text: 看我的 Skill
    color: skills
  - name: 網站
    items: [Hugo, HTML／CSS, Python]
    link: https://github.com/YongRui0402/BDGG_blog
    link_text: 看這個站的原始碼
    color: prints
---

這個部落格本身也是一件作品：原稿、版型、建置與部署的設定全部公開在 [GitHub](https://github.com/YongRui0402/BDGG_blog)，每一項功能怎麼決定、怎麼驗證，都記在 repo 的[開發紀錄](https://github.com/YongRui0402/BDGG_blog/blob/main/docs/features.md)裡。
