# BDGG 部落格

BDGG 的個人網站:3D 列印、自己寫的工具、給 AI agent 用的 skill,還有文章與筆記。
用 [Hugo](https://gohugo.io/) 產生,由 GitHub Actions 建置、GitHub Pages 託管。
原稿、版型、建置設定都在這個 repo 裡,沒有放在別處的部分。

- 站台:<https://blog.羊.tw/>
- RSS:<https://blog.羊.tw/index.xml>
- 作者:BDGG(筆名)。介紹與聯絡方式在[關於頁](https://blog.羊.tw/about/)

## 這個站有什麼

- **寫 Markdown、`git push` 就上線**。中間沒有其他步驟;做完 8 項功能時統計的 27 次部署,從 push 到部署完成是 22 到 94 秒。
- **文章頁**:程式碼上色與一鍵複製、目錄、文首重點與文末一句話、超過一年沒更新的過期提示。
  深淺色預設跟著系統設定,也可以按頁首的檯燈切換(會記住選擇),手機上(360px 寬)不會橫向捲動。
- **作品**:3D 列印、工具各一個分區,一件作品一個目錄;Skill 的名單在一個檔案裡。
- **找文章**:標籤、列出全部文章的「文章」頁、
  [站內搜尋](https://blog.羊.tw/search/)(中英文都可以;走錯網址時 404 頁也能搜)。
- **被找到與被訂閱**:全文 RSS、sitemap、貼到社群時的標題、摘要與圖。
- **自製版型**,沒有外部佈景主題。瀏覽器端只有七支小腳本(檯燈開關、複製程式碼、搜尋、相簿、Skill 便利貼、文章導引欄、圖片放大),沒有前端套件,也沒有建置用的 Node 相依。

沒有留言、分享按鈕與追蹤碼(GA4 的欄位留著,ID 是空的)。

## 在本機跑

需要 Linux、`make`、`curl`、`python3`(3.11 以上)。Hugo 不用自己裝 ——
第一次執行時會依 [`.hugo-version`](.hugo-version) 下載同一版到 `.hugo-bin/`。

```
make preview   # 本機預覽(含草稿),網址會印在終端機上,存檔即重新整理
make check     # 建置 + 成品檢查
make help      # 列出全部指令
```

push 到 `main` 之後,GitHub Actions 跑同一道 `make check`,通過才部署;沒過的話線上的站停在上一版。

## 怎麼發一篇文

```
make new POST=posts/my-post    # 依範本開一篇:content/posts/my-post.md
make preview                      # 邊寫邊看(草稿也看得到)
```

寫完之後把 front matter 的 `draft: true` 改成 `false`,然後:

```
make check
git add content/posts/my-post.md
git commit -m "post: 文章標題"
git push
```

push 之後通常半分鐘左右,文章會出現在 `https://blog.羊.tw/posts/my-post/`,中間沒有其他步驟。

幾件要知道的事:

- **分區有四個**:`prints` 3D 列印、`tools` 工具、`posts` 文章、`skills` Skill × MCP。
  文章一律放 `posts`,技術、學習、生活這些主題用標籤分;另外三個分區放的是作品。
- **作品**的加法見下面「怎麼加一件作品」。
- **首頁的自我介紹**是 `content/_index.md`,標語是 `hugo.toml` 的 `tagline`。
- **分區的介紹**(選填)寫在 `content/<分區>/_index.md` 的內文,會顯示在該分區頁的標題底下。
- **標籤**寫在 front matter 的 `tags`,中文、英文都可以:`tags: [Claude Code, 踩坑]`。每個標籤有自己的頁面,
  全部的標籤在 <https://blog.羊.tw/tags/>。畫面上顯示的就是你寫的樣子(大小寫不會被改)。
  **同一個標籤每一篇要寫得一樣**:`MCP` 與 `mcp`、`GitHub Pages` 與 `github-pages` 會被當成同一個標籤,
  兩種寫法並存時 `make check` 會失敗,並指出是哪兩篇。
- **網址**是 `/<分區>/<slug>/`。`slug` 預設等於檔名,用英文小寫與連字號;發布之後不要再改。
- **`draft: true` 的文章不會上線**,但這個 repo 是公開的,原稿在 GitHub 上仍然看得到。
- **日期在未來的文章不會出現**,而且建置不會報錯。範本填的是開檔當下的時間,手改日期時留意這一點。
- **連到站內的其他文章**寫一般的 Markdown 連結,路徑從站台根算起或寫檔名都可以:
  `[字](/posts/other-post/)`、`[字](other-post.md)`。寫錯的連結 `make check` 會擋下來。
- **圖片**放在文章旁邊:把文章改成目錄 `content/posts/my-post/index.md`,圖放進同一個目錄,
  內文寫 `![說明](圖檔.png)`。
- **封面**:圖放 `assets/covers/`(橫式 16:9),front matter 寫 `cover: 檔名.jpg`。沒寫會用 `default.jpg`,
  貼到社群時就是用這張當預覽圖。封面只出現在文章頁(自己有寫的才顯示),首頁與列表不放圖。
- **開頭卡片**寫在 front matter 的 `card`(問題、收錄範圍、結論、適合誰、需要準備、先備文章,挑需要的填),
  會排在封面上方。欄位名稱寫錯時 `make check` 會失敗。
- **`description` 寫一句話**:它會出現在搜尋結果、貼到社群時的預覽,以及 RSS 閱讀器裡。
  沒寫的話會取內文開頭的 160 個字。
- **程式碼區塊**記得標語言(` ```bash `、` ```ts `),才會上色。
- **內文不要直接寫 HTML 標籤**(例如 `<b>字</b>`):Hugo 會略過它並給一個警告,`make check` 把警告當成失敗。
  要在文章裡提到某個標籤,寫成行內程式碼。
- **站內搜尋**的索引每次建置重新產生,文章 push 上線之後就搜得到,不必另外做什麼。
  標題、標籤、`description` 與內文都會搜,標題命中的排最前面。
- **關於頁**是 [`content/about.md`](content/about.md),放在 `content/` 根目錄、不屬於任何分區,所以不會出現在首頁、
  「文章」頁與 RSS 裡。改它和改文章一樣:編輯、`make check`、push。它掛在選單上,不要把它設成草稿。
  自我介紹、技能與 email 都在它的 front matter,一項技能一塊。
- front matter 各欄位的用途寫在範本 [`archetypes/default.md`](archetypes/default.md) 的註解裡。

## 怎麼加一件作品

3D 列印:

```
make new-print NAME=cable-hook    # 開出 content/prints/cable-hook/index.md
# 把照片放進 content/prints/cable-hook/
make photos                       # 轉正、縮小、拿掉拍攝地點
make preview                      # 填 index.md,邊填邊看
```

工具改用 `make new-tool NAME=my-tool`,其餘一樣。寫完把 `draft: true` 改成 `false`,`make check`、commit、push。

- 每個欄位做什麼寫在開出來的檔案裡。**只有名稱與說明一定要填**,其他沒寫的就不顯示。
- **照片**放進目錄就好,不用登記:照檔名排序,第一張是封面,所以檔名用 `01-`、`02-` 開頭。直式橫式都可以。
- **零件尺寸**(`parts`)填長、寬、高,就會畫出照實際比例的切割墊。
- **工具**有填 `open`(網址)的放進上半部的大視窗,沒填的放在「架在自己的機器上」。
- 順序是新的在前,首頁也自動換上最新的。想固定排前面就寫 `weight: 1`。
- index.md 的內文是選填的,寫了會接在作品底下。

Skill 的名單在 [`data/skills.toml`](data/skills.toml)。**只能列公開的 skill**:`make check` 會用沒有登入的身分打開每個連結,
打不開就不讓你發布。私有 skill 的名字也不要寫進任何檔案,這個 repo 是公開的。

同一頁下半部的 MCP 名單在 [`data/mcp.toml`](data/mcp.toml),要加一個就多寫一段 `[[servers]]`。

## 這個 repo 裡有什麼

| 路徑 | 內容 |
|---|---|
| `content/` | 文章與單頁的 Markdown 原稿。一個目錄一個分區;根目錄的 `about.md`、`search.md` 是單頁 |
| `layouts/` | 版型。`_default/` 是各種頁面,`partials/` 是共用的片段,`index.json` 產生搜尋索引,`rss.xml` 產生 feed |
| `assets/` | 樣式(`main.css`、程式碼上色的 `syntax-*.css`、深色的 `dark.css`)與幾支腳本,建置時壓縮並加上指紋 |
| `static/fonts/` | 手寫字型的精簡版,由 `make fonts` 產生,授權在同目錄的 `LICENSE.txt` |
| `data/skills.toml` | Skill 頁的名單與說明 |
| `data/mcp.toml` | Skill 頁下半部的 MCP 名單 |
| `static/` | 原樣複製的檔案:favicon 與預設的社群分享圖 |
| `archetypes/` | `make new`、`make new-print`、`make new-tool` 用的範本 |
| `hugo.toml` | 站台設定:網址、選單、分區的網址規則、輸出格式 |
| `Makefile`、`.hugo-version` | 建置指令,以及釘住的 Hugo 版本(只寫在這一個檔案) |
| `scripts/` | 成品檢查(`check_public.py`)與它的測試,照片與公開連結的檢查,以及重畫分享圖的腳本 |
| `.github/workflows/deploy.yml` | push 到 `main` → `make check` → 部署到 GitHub Pages |
| `docs/` | 開發紀錄,見下面 |

## 建置時檢查什麼

`make check` 依序做七件事,任何一件沒過就是失敗:

1. 照片裡沒有拍攝地點(原檔在公開的 repo 裡任何人都下載得到),也沒有網頁不能用的 HEIC
2. 標題與說明用到的字都收進手寫字型了。有新的字時照提示跑 `make fonts`(需要 [uv](https://docs.astral.sh/uv/)),把產生的檔案一起 commit
3. 刪掉上一次的 `public/`(Hugo 不會自己清掉已經不存在的頁面)
4. `hugo --gc --minify --panicOnWarning`:警告一律當成失敗,包含找不到版型與已棄用的寫法
5. 先測檢查器自己:57 個測試,拿假成品確認每一種要擋的情況真的會擋、不該擋的不會誤擋
6. 檢查成品:
   - 每個站內連結、圖片、樣式、腳本都在 `baseURL` 底下,而且指向存在的檔案
   - 沒有草稿(頁面上與搜尋索引裡都不能有)
   - 給站外讀的網址(canonical、社群分享的 meta、RSS、sitemap、`robots.txt`)都是完整的 https 網址,而且指向存在的檔案
   - 每一頁的 canonical 是它自己的位置
   - 成品裡沒有 `192.168.` 開頭的位址
7. 首頁與作品頁的 GitHub 連結,不登入也打得開。連不上網路時只提醒,不算失敗

改了 `hugo.toml` 的站名、標語或 `baseURL`,要重畫分享圖並把新的圖一起 commit:
`python3 scripts/make_og_image.py`(需要 Pillow 與 Noto Sans CJK 字型;不在 `make check` 裡)。

## 開發紀錄

這個站的版型來自作者既有的部落格,這個 repo 是把它搬成「原稿、版型、建置、託管全部在 GitHub 上」的版本:
8 項功能一項一項加上來,直接提交到 `main`,每一筆都單獨建置過(唯一的例外是一筆刻意弄壞、
用來驗證「建置失敗時不會部署」的 commit,下一筆就還原)。過程同時用來試三支開發流程的 skill
(Double Diamond、Conventional Commits、Trunk-Based Development),所以留下的紀錄比一般的專案多:

- [`docs/requirements.md`](docs/requirements.md) —— 為什麼這樣做:需求怎麼收斂、考慮過哪些做法、驗收條件與驗收的結果
- [`docs/features.md`](docs/features.md) —— 一項一項怎麼做:每項功能的規格,以及過程中定下、之後要沿用的做法
- [`docs/skill-notes.md`](docs/skill-notes.md) —— 三支 skill 的試用心得:哪裡有幫助、哪裡卡住或多餘

要改版型或加功能,先讀 `docs/features.md` 的「已定下的做法」—— 連結的寫法有固定的規則,站台換位置時才不會壞。

## 授權

- 程式碼(版型、樣式、腳本、設定、workflow):[MIT](LICENSE)
- 文章(`content/`):[CC BY 4.0](LICENSE-content.md)
