# saba-dream-planner
鯖魚說囉｜2027夢想手帳設計館。八大藝術畫風、16款功能模板，免費客製化個人專屬手帳。

## 本機使用與 GitHub Pages

純靜態 HTML、CSS、JavaScript，無需安裝執行期套件。從儲存庫的上一層執行 `python -m http.server 8091 --bind 127.0.0.1`，開啟 `/saba-dream-planner/`。Pages 可直接使用 main 根目錄。所有資源採用相對路徑。

- 點選畫風後進入手帳設計，點選文字或框線，使用工具區修改。新增的表格為 4 × 4，請用文字元件填寫。模板內各元件獨立移動，調整框線大小時文字位置不會連動。
- P03 為全年月曆，P05 與 P06 可切換月份。自訂版保留標題、姓名與日期，移除提示。空白版從空白內容開始。
- 草稿儲存在目前瀏覽器的 localStorage，依模板、版本和適用月份區分。畫風為全域共用。共用裝置請留意其他使用者可讀取草稿，清除網站資料後無法復原。
- PNG 為 2480 × 3508，PDF 為同解析度點陣圖嵌入單頁 A4。請優先使用站內列印按鈕載入原圖，瀏覽器快捷列印使用目前預覽。實體印表機請選符合頁面。
- 使用裝置內建字型，手寫體效果依裝置而異。

## 正式素材與贊助

將具有使用權的 A4 直式 WebP 放入 `assets/thumb`、`assets/preview` 與 `assets/original`，建議寬度分別為 240、1240、2480 像素。檔名以兩位數畫風代碼命名，例如 `01.webp`。預留中央書寫區。三份皆就緒後在 app.js 的 config.art 加入該代碼字串。目前無正式插畫，首頁圖案及封面僅作介面示意。濃淡只影響正式插畫。

取得正式公開網址後設定 config.sponsor，若有正式 QR Code，再將 config.qr 指向站內圖片並將 showQR 設為 true。請勿提交私人資料、金鑰或金流憑證。

## 驗證

測試需 Python、playwright、PyMuPDF、Pillow 與 /usr/bin/chromium。啟動上述本機伺服器後，在儲存庫根目錄執行：

```sh
python tests/smoke.py
python tests/art.py
python tests/templates.py
```

測試使用 Chromium 模擬手機及桌面，素材測試攔截本機請求並回傳記憶體內的色塊。實機 Safari、Android 下載及實體印表機需另行驗收。
