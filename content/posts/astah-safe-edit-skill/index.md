---
title: 讓 AI 改 Astah 的圖，怎麼確認它沒有動到別的地方？
date: 2026-12-30T11:50:00+08:00
slug: astah-safe-edit-skill
tags: [Claude Code, MCP, Astah, UML]
toc: true
cover: astah-safe-edit.jpg
description: 用一份 skill 和一支比對腳本，讓 Claude Code 改 Astah 的圖之前先列清單，改完用 diff 證明只動了該動的地方。附 UNO 實測。
card:
  問題: AI 改完圖只說「改好了」，但一張圖有幾十個元素，很難用眼睛確認它有沒有動到別的
  結論: 改之前先備份、列清單，改完把前後的模型列成文字，用 diff 逐行對照清單
  適合誰: 已經讓 AI 操作 Astah，想放心讓它修改既有圖的人
  需要準備: Claude Code、Astah Professional 和社群外掛
  先備文章: 用 Claude Code 操作 Astah 畫類別圖
takeaway: 不要只看 AI 說改了什麼，要看改之前和改之後差了什麼。
draft: false
---

請 AI 從頭畫一張圖，畫錯了重來就好。請它**修改已經整理好的圖**就不一樣了：改完之後，你怎麼知道它沒有順手動到別的地方？

這篇是我現在的做法：改之前先列清單，改完用文字比對。文章裡有一份 skill 和一支腳本，都可以直接複製。

## 這次要改的圖

圖是[上一篇](/posts/design-pattern-conflict-skill/)做好的 UNO 設計圖，有 20 個左右的類別和 10 張便利貼。這次要加一種新的功能牌：

```text
這個 UNO 類別圖要加一種功能牌「交換手牌」：出牌的人和下一位玩家交換整副手牌。請直接改 Astah 目前開著的圖。
```

聽起來只要加一個類別。修改前，功能牌有四種：

![修改前的類別圖局部，四種功能牌繼承 ActionCard，旁邊的便利貼寫著三種牌的效果](before.png)

## 只看圖，很難發現的事

我先不給任何規則，直接請 Claude Code 改。大約一分鐘就完成了，結果也很好：新類別、玩家要多的操作、整副牌的張數都改對了。

但我把前後的內容拿來比對，有一張舊的便利貼往上移了一點，它的回報沒有提到。

這次只是小事，圖也沒有變亂。問題是**如果沒有比對，我不會知道**。另外它也沒有先備份，還有兩條規則是改完才問我。

## 改圖的順序

1. **備份**，並把目前的內容列成文字。
2. **列出修改清單**，停下來等我同意。
3. **分段修改**，一段只做一件事。
4. **再列一次文字，用 `diff` 比對**，每一行都要對得到清單。
5. **看圖**，再存檔。

### 清單分成三區

這是它實際列出來的，我只縮短了文字：

| 分區 | 項目 |
|:--|:--|
| 你要求的 | 新增 `SwapHandsCard`，繼承 `ActionCard` |
| | 新增它的 `applyTo` 操作 |
| 一定要跟著改的 | `Player` 新增 `swapHandWith`，不然沒有辦法交換手牌 |
| | 整副牌的張數從 68 改成 76 |
| 建議，但可以不改 | 功能牌的便利貼加上新效果 |
| | 規則的便利貼加上問題 2 的答案 |

我的要求只有第一區。第二區是**沒說出口、但不改就會前後矛盾**的地方，例如整副牌的張數。

它同時問了兩個問題：

1. 新牌有幾張？
2. 最後一張出的剛好是「交換手牌」，算誰贏？

第二題問得很好。如果先交換再判斷，手牌變空的會是下一位玩家，反而變成對方獲勝。

### 用文字比對，不靠記憶

圖很難逐一比對，文字就簡單多了。我用一支腳本，把每個類別、操作、關聯、便利貼和框的位置各列成一行：

```text
位置 ClassDiagramOOD SkipCard (1400, 781, 189, 62)
操作 SkipCard.applyTo(game : Game) : void
繼承 SkipCard -> ActionCard
關聯 Deck -> Card (cards, 0..68)
```

改完再列一次，用 `diff` 比較。這是實際的結果，`>` 是多出來的，`<` 是被換掉的，為了好讀我省略了便利貼的內文：

```diff
> 類別 SwapHandsCard
> 繼承 SwapHandsCard -> ActionCard
> 操作 SwapHandsCard.applyTo(game : Game) : void
> 位置 ClassDiagramOOD SwapHandsCard (2282, 781, 189, 62)
> 操作 Player.swapHandWith(other : Player) : void
< 關聯 Deck -> Card (cards, 0..68)
> 關聯 Deck -> Card (cards, 0..76)
```

再加上兩張便利貼的文字和大小，就是全部的差異。每一行都對得到清單。沒出現在這裡的類別、操作、關聯和便利貼，就是沒有動到。線的走法和顏色不在比對範圍，要看圖確認。

改完的圖：

![修改後的類別圖局部，多了第五種功能牌 SwapHandsCard，便利貼也多了一行效果](after.png)

完整的圖在這裡，點圖可以看大圖：

[![加入交換手牌後的完整 UNO 設計類別圖](full.png)](full.png)

## 做一份自己的 skill

先照[這篇](/posts/astah-mcp-claude-code/)裝好社群外掛，並確認 Claude Code 連得上。

### 1. 建立 skill

在專案資料夾裡建立 `.claude/skills/astah-safe-edit/SKILL.md`：

```markdown
---
name: astah-safe-edit
description: 修改既有的 Astah 圖時使用。改之前先備份並列出修改清單等使用者同意，改之後用文字比對證明只動了清單上的項目。使用者提到改 Astah、改類別圖、加類別、刪操作、調整關聯時使用。
---

# 流程

1. **確認專案**：查目前開的是哪個專案、有沒有還沒存檔的變更。有未存檔的變更就停下來問。
2. **留下改之前的樣子**：
   - 把 `.asta` 複製成 `改之前.asta`。
   - 用 `run_astah_api_script` 執行 `scripts/list-model.js`，把輸出原封不動存成 `改之前.txt`。
   - 匯出一張圖看過。
3. **寫修改清單**：存成 `修改清單.md`，分成三區，每一項寫清楚類別、操作或關聯的名稱：
   - **你要求的**：使用者的話直接對應到的修改。
   - **一定要跟著改的**：不改的話，圖會前後矛盾。寫出理由。
   - **建議，但可以不改**：寫出理由和不改的影響。
4. **停下來**，等使用者同意。需求有不清楚的地方，在這時一起問。
5. **分段修改**：一段只做一件事，順序是先改模型，再放到圖上，最後調整位置。一段失敗就停下來查原因，不要接著做下一段。
6. **比對**：再執行一次 `scripts/list-model.js`，存成 `改之後.txt`，用 `diff 改之前.txt 改之後.txt` 比對。
   - 每一行差異都要對得到清單上的一項。對不到就復原那一項，再比一次。
   - 清單上的每一項都要在差異裡找得到。找不到就是漏做。
   - 差異裡的「位置」是框的座標和大小。舊元素有移動的話，寫出為什麼。
7. **看圖**：匯出圖片，檢查框有沒有重疊、線有沒有穿過框、文字有沒有被壓到。
8. **存檔並回報**：貼出 `diff` 的結果，寫出每一行對應清單的哪一項。

# 規則

- 清單以外的類別、屬性、操作、關聯和便利貼，不新增、不刪除、不改名。
- 只移動新加的元素。放不下時才移動旁邊的，並寫進回報。
- 新元素的顏色、對齊和走線，照圖上同類元素的樣子。
- 刪除類別之前，先列出會跟著消失的關聯。
```

### 2. 放進比對腳本

在同一個資料夾建立 `scripts/list-model.js`。它只讀取，不會改圖：

```javascript
// 把目前專案的類別、屬性、操作、關係、便利貼和框的位置列成文字，一行一項，排序後輸出。只讀不改。
var IClass = Java.type('com.change_vision.jude.api.inf.model.IClass');
var IPackage = Java.type('com.change_vision.jude.api.inf.model.IPackage');
var out = [];
function list(a) { return a ? Java.from(a) : []; }
function name(x) { return x ? String(x.getName()) : '?'; }
function mult(end) {
  return list(end.getMultiplicity()).map(function (m) {
    var show = function (n) { return n === -1 ? '*' : String(n); };
    // 沒有用數字設定時，getLower() 會是 -100，改讀文字
    var asText = m.getLower() === -100;
    var low = asText ? String(m.getLowerString()) : show(m.getLower());
    var up = asText ? String(m.getUpperString()) : show(m.getUpper());
    return up === '' || up === '-100' || up === low ? low : low + '..' + up;
  }).join(',');
}
function visit(owner) {
  list(owner.getOwnedElements()).forEach(function (e) {
    if (e instanceof IClass) readClass(e);
    else if (e instanceof IPackage) { out.push('套件 ' + name(e)); visit(e); }
  });
}
function readClass(c) {
  var n = name(c), tags = list(c.getStereotypes()).map(String);
  if (c.isAbstract()) tags.push('abstract');
  out.push('類別 ' + n + (tags.length ? ' <' + tags.join(',') + '>' : ''));
  list(c.getAttributes()).forEach(function (a) {
    var s = a.getAssociation();
    if (!s) { out.push('屬性 ' + n + '.' + name(a) + ' : ' + a.getTypeExpression()); return; }
    out.push('關聯 ' + n + ' -> ' + a.getTypeExpression() + ' (' + name(a) + ', ' + mult(a) + ')');
  });
  list(c.getOperations()).forEach(function (o) {
    var ps = list(o.getParameters()).map(function (p) { return name(p) + ' : ' + p.getTypeExpression(); });
    out.push('操作 ' + n + '.' + name(o) + '(' + ps.join(', ') + ') : ' + o.getReturnTypeExpression() + (o.isAbstract() ? ' <abstract>' : ''));
  });
  list(c.getGeneralizations()).forEach(function (g) { out.push('繼承 ' + n + ' -> ' + name(g.getSuperType())); });
  list(c.getClientRealizations()).forEach(function (r) { out.push('實作 ' + n + ' -> ' + name(r.getSupplier())); });
  list(c.getClientDependencies()).forEach(function (d) { out.push('依賴 ' + n + ' -> ' + name(d.getSupplier())); });
}
function readDiagram(d) {
  list(d.getPresentations()).forEach(function (p) {
    var type = String(p.getType()), isNote = type === 'Note';
    if (!isNote && !(p.getModel() instanceof IClass) || !p.getRectangle) return;
    var text = isNote ? String(p.getLabel()).replace(/\s*\n\s*/g, ' / ') : name(p.getModel());
    if (isNote) out.push('便利貼 ' + text);
    var r = p.getRectangle();
    out.push('位置 ' + name(d) + ' ' + text.slice(0, 20) + ' (' + [r.x, r.y, r.width, r.height].map(Math.round).join(', ') + ')');
  });
}
visit(astah.getProject());
list(astah.getProject().getDiagrams()).forEach(readDiagram);
print(out.sort().join('\n'));
```

你不用自己執行，AI 會透過外掛在 Astah 裡面跑。

### 3. 確認 Claude Code 讀得到

在這個資料夾重新啟動 Claude Code，輸入 `/`。

**看到什麼才算對**：清單裡有 `astah-safe-edit`。

### 4. 請它改一次圖

先在 Astah 打開要改的專案並存檔，再告訴 Claude Code 要改什麼。

**看到什麼才算對**：它列出修改清單並停下來，資料夾裡多了 `改之前.asta`、`改之前.txt` 和 `修改清單.md`，Astah 裡的圖還沒有變。

### 5. 同意之後看差異

```text
同意，全部做。
```

**看到什麼才算對**：回報裡有 `diff` 的結果，而且每一行都寫出對應清單的哪一項。

不想做的項目，直接說編號就好，例如「第 6 項不要」。

## 有 skill 和沒 skill，差在哪裡

同一張圖、同一句提示，各跑一次：

| | 沒有 skill | 有 skill |
|:--|:--|:--|
| 類別、操作和關聯 | 改對了 | 改對了，結果幾乎一樣 |
| 沒寫清楚的規則 | 改完才問 | 改之前就問 |
| 備份 | 沒有 | 有 |
| 移動舊的元素 | 移了一張便利貼，沒有回報 | 位置都沒變，兩張便利貼變大，有回報 |
| 花費時間 | 約 1 分鐘 | 約 3 分鐘，不含我回答的時間 |

所以 skill 沒有讓它改得更正確。多花的兩分鐘，換到的是**先讓我決定，以及事後查得到**。

## 比對還找到我自己的錯

正式比較之前，我先試跑過一輪。那次它在清單上寫：`Game` 沒有辦法告訴別人「下一位是誰」，所以要多加一個操作。

但程式裡明明有。回頭一看，是**我畫圖時漏了**兩個操作。補上之後重跑，它就不再要求修改 `Game` 了。

如果它直接動手，圖上就會多一個不需要的操作，我也不會發現圖和程式不一樣。

那次試跑也改進了腳本。原本沒有列出便利貼和位置，所以就算便利貼被改掉，也比不出來。

## 如果是整張圖要重排

這份 skill 適合小修改，不適合重排整張圖，因為每個框都會移動，比對會出現一大堆「位置」。

重排時我會分開做，而且一個階段只處理一件事：

1. 先排好同一組的類別，例如父類別和它的子類別。
2. 再決定每一組放在哪裡。
3. 接著處理跨組的線。
4. 最後才放便利貼。

每個階段看過再繼續，因為前面的位置一改，後面的線就要重拉。比對時只看「位置」以外的行，應該要完全沒有差異。配色和走線的規則，我寫在[讓 AI 畫的 UML 有固定讀法](/posts/astah-mcp-layout-skill/)。

## 什麼時候不需要

- **圖才剛開始畫**：內容還會大改，直接改比較快。
- **只改一個名字**：自己在 Astah 裡改就好。

圖已經給別人看過，或程式會照著它寫的時候，才值得多花這幾分鐘。

## 常見問題

### 改錯了怎麼還原

關掉專案，打開 `改之前.asta`。

### 線有沒有移動，也比得出來嗎

比不出來。腳本只列出框的位置，沒有列出線的轉折點，所以最後還是要看一次圖。顏色也沒有列進去。

### 循序圖可以用嗎

腳本只讀類別圖的內容，不會列出循序圖的訊息。

## 測試環境與沒測到的部分

- **環境**：2026-12-30，Linux、Astah Professional 12、Astah Pro MCP 0.3.9、Claude Code（模型是 Opus 5.6）。
- **圖是較早的版本**：這裡改的 UNO 設計圖還沒有分模組，和其他篇的最新版不同。
- **次數很少**：正式比較只各跑一次，你的結果會不一樣。
- **事先設定過**：我先允許了外掛的工具和複製、比對檔案的指令，並停用外掛裡 4 支內容很長的指南工具。
- **分階段重排**：是我平常的做法，沒有用這份 skill 測過。
- **沒測過**：刪除類別、多張圖的專案，以及放在套件裡的圖。最後一種腳本目前不會列出便利貼和位置。

改圖在整套設計流程裡的位置，寫在[把物件導向設計拆成 8 支 skill](/posts/ooadp-skill-workflow/)。

這篇由我和 Claude Code 一起討論、測試，再由它整理成文。
