# 鯖魚說囉｜夢想手帳設計館 V1.3 審核版

[Windows Intel Arc 本機批次製圖與審稿說明](arc/README.md)

此目錄沿用 PR #1。開發分支仍是 Pages 的來源，保留 Jekyll 對底線目錄的預設排除規則。未驗收前勿將本目錄設為網站來源，勿合併或發布。舊版 proof 資料夾未加入新版建置。

## 素材狀態

正式滿版雙角色原圖 0/384。金色雙角色 Logo 與 F04 童話手寫體及網頁輸出授權尚缺。01 × P01 與 01 × P02 各有一份 1055 × 1491 的構圖試稿，僅用於單檔審稿預覽，未登錄為正式素材。程式匯入、視覺核對及品牌驗收分開記錄。不能從空白版型的測試結果推定美術通過。

## 檔案與圖層

- catalog.js 保留 24 個既有畫風代碼與 P01 至 P16。每張 L01 的索引固定為畫風--模板，例如 01--P01，同張不得跨配對重用。故事由每張原畫自行表達。不同月份、文字版本使用相同配對的原畫，草稿依畫風、模板、版本、適用月份在瀏覽器獨立儲存。舊版草稿留在原鍵，不會覆寫。
- L01 交付檔例如 01--P01--both.png。直式原生 2480 × 3508，sRGB、滿版不透明。鯖魚與花豹須同時在原畫內。雙角色標記只代表供稿者確認，程式無法判斷物種、生命感或是否曾放大。原始 PNG 請留在站外保存。網站衍生檔置於 assets/original、assets/preview、assets/thumb，檔名如 01--P01.webp，寬度依序為 2480、1240、240。選取配對時只載入該圖預覽，輸出才取高清檔，缺圖不借用別張圖。沿用舊版手動貼圖功能，不能取代原畫內的角色。
- L02 半透明功能表格、圓潤不規則框線。L03 文字、日期及姓名。L04 只讀取正式 logo.png，保持原始檔位元組、色彩及長寬比，右下角等比縮放。缺件時只在編輯器顯示提示，輸出不畫替代標誌。F04.woff2 待補，缺件時用裝置字型。
- 每次輸出一張 PNG 或一頁 A4 PDF。PDF 使用單張高畫質 JPEG，可能有壓縮差異。預覽與輸出使用同一個 paintPage，沒有拼圖下載路徑。

## 逐張製作指令

在 _review 目錄執行。ASSETS.csv 包含 384 個配對、交付檔名、個別場景、構圖提示與生成種子。第一條指令輸出可直接交給 ChatGPT 製圖的單張提示。第二條依目前 inventory.js 更新待補清單。

```sh
python production.py 01--P01
python production.py --ledger ASSETS.csv
python production.py --missing --output /tmp/candidates > /tmp/prompts.txt
```

第三條指令將尚未匯入且無同名候選檔的單張提示輸出成文字，每行一張。可逐行交給製圖工具。預設只列提示，帶 --model 才執行繪製。

如另有 stable-diffusion.cpp 的 sd-cli、足夠記憶體、ImageMagick 及有使用權的本機 SDXL 模型，可執行以下單張候選圖命令。將模型路徑換成實際檔案。本機生成分支在目前雲端環境未實機驗證。此步驟不使用金色 Logo，也不自動核准或匯入。

```sh
python production.py 01--P02 --model /path/to/model.safetensors --output /tmp/candidates
python production.py --missing --model /path/to/model.safetensors --output /tmp/candidates
```

第二條命令會依序處理缺件，資源需求高，請先驗證模型能完成單張繪製。重新執行會跳過已匯入的配對與候選目錄中既有的同名 PNG。候選檔仍須逐張檢視。命令請求 2496 × 3520 並裁去左右各 8 像素及上下各 6 像素，不放大。模型不支援該解析度或記憶體不足時須更換可用的高解析度製圖工具。仔細檢查構圖、鯖魚和花豹後才將單張候選檔改為 --both.png 結尾。模型生成的近似畫面、拼圖、缺角、文字烙印、僅改色或以 Logo 補角色均不合格。

## 匯入

將已核對的單張或多張原圖、正式金色雙角色 logo.png、F04.woff2 依實際到件情況放入站外資料夾，授權文件另存。可單獨交付其中任一檔案。

```sh
python import-art.py /path/to/incoming --check
python import-art.py /path/to/incoming
python production.py --ledger ASSETS.csv
```

檢查畫風及模板範圍、雙角色檔名、尺寸、透明度、解碼像素 SHA-256 及含水平、垂直翻轉的近似構圖指紋。比對本批與先前已匯入的其他配對。指紋可能誤判或漏判，仍需逐張美術複核。同配對再匯入會更新該組衍生檔。Logo 直接複製到 assets/brand/logo.png。字型直接複製到 assets/fonts/F04.woff2。

## 預覽與測試

```sh
site=$(sh build.sh)
python -m http.server 18721 --bind 127.0.0.1 -d "$(dirname "$site")"
```

路徑為 /saba-dream-planner/。停止伺服器後執行下列測試。需要 Python、Chromium、Playwright、Pillow、PyMuPDF 和 ImageMagick 6。合成像素測試只在暫存目錄執行。第二個及後續參數可加入多張獨立 A4 比例的 PNG 試稿，命名為畫風--模板-draft.png。封裝器會拒絕錯誤代碼及完全相同的試稿檔案。試稿不登錄為正式原畫。正式全庫使用分檔預覽，避免將全部原圖嵌入一個 HTML。

```sh
sh tests/run.sh /tmp/results
sh tests/run.sh /tmp/proof /path/to/01--P01-draft.png /path/to/01--P02-draft.png
sh tests/all_downloads.sh /tmp/downloads.csv
```


最後一條指令在 18723 埠啟動隔離網站，由四個 Chromium 頁面分配 384 個配對，實際按下下載按鈕，逐檔核對配對、檔名唯一性、PNG 尺寸與檔案校驗、PDF 單頁 A4 和嵌入影像尺寸。每次檢查後刪除該測試暫存檔，全部成功才產生 CSV。此測試使用網站的庫存狀態，不會載入離線構圖試稿。缺件版型的通過紀錄不等於該張已完成美術。
