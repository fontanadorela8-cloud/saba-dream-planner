# 鯖魚說囉 V1.3｜Intel Arc 本機製圖審稿版

## Windows 快速開始

1. 使用 Windows x64、支援 PyTorch XPU 的 Intel Arc 與最新 Intel 驅動。建議 32 GB 以上 RAM、16 GB 以上顯示記憶體，實際需求待實機驗證。工作磁碟至少留 25 GiB，系統磁碟另留 25 GiB 給快取和環境，退件多時需更多空間。若 torch 無法載入 DLL，檢查 Microsoft Visual C++ 2015–2022 x64 執行階段。
2. 完整解壓至可寫入的短路徑，如 D:\Saba。雙擊 Start.cmd。請勿同時啟動兩份。首次安裝需要網路，會從 GitHub、PyPI、PyTorch、Hugging Face 下載 uv、Python 3.12、相依套件與模型。使用者目錄下的 %LOCALAPPDATA%\SabaArc13 存放工具與獨立環境。使用本機算力，不用付費 API。模型條款請見 [SDXL](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) 和 [OWLv2](https://huggingface.co/google/owlv2-base-patch16-ensemble)。
3. 首次通過初篩後可雙擊 Preview.cmd，結束時也會開啟本機審稿網站。保持視窗開啟，瀏覽 http://127.0.0.1:18732/ 並重新整理取得最新清單。只在本機供應 work/site，不推送、不發布。不要直接開 HTML，以免瀏覽器限制畫布下載。
4. Ctrl+C 停止。重新執行會略過已匯入項目及同種子退件。下列命令在解壓後有 Start.cmd 的資料夾以命令提示字元執行，原始碼則在 _review\arc 內執行。

~~~bat
Start.cmd --check
Start.cmd --limit 1
Start.cmd
Start.cmd --attempts 3
~~~

依序為核對佇列、試跑一組、全量續跑、允許第三個種子。預設每組最多兩次。若顯存不足，另開命令提示字元，在同一目錄執行以下命令。逐層卸載會較慢，仍可能超出硬體容量。

~~~bat
set SABA_LOW_MEMORY=1
Start.cmd --limit 1
~~~

若模型站點受限，可將 SABA_SDXL 和 SABA_OWL 環境變數指向各自完整的可信本機模型資料夾，SDXL 需要 Diffusers fp16 safetensors。無法載入時保留進度，不用小圖替代。

## 檔案與驗收

工作目錄為 _review\arc\work。ASSETS.csv 是初始清冊，實際進度見 work/site/inventory.js 與 work/events.jsonl。紀錄包含每次秒數、退件原因、已匯入數和依本輪平均推算的剩餘時間，不含安裝與模型載入。剩餘時間只估本輪，未保證全數通過。

- 交叉核對 catalog.js 和 ASSETS.csv，每組使用不同種子和精簡情境提示。SDXL 直接產生 2496 × 3520，左右各裁 8、上下各裁 6 像素，保留 2480 × 3508。高於模型常用解析度，有物件重複與構圖變形風險。
- pending 存放待處理圖。尺寸、RGB、亮度分布、過白角落、像素雜湊及鏡像感知指紋檢查後，在全圖和下半部用 OWLv2 檢查魚與豹的不同位置。退件留在 rejected。偵測含一般魚類，可能誤判物種或漏掉小角色。
- accepted/01--P01--both.png 等為初篩候選。site/assets 的 thumb、preview、original 各放 240、1240、2480 像素寬 WebP。網站自動登錄為待驗收。需逐張確認鯖魚與花豹、原創性、畫面滿版、書寫區及品牌位置；不得將初篩數當作完成數。L04 保留空位，沒有重畫 Logo。F04 仍待正式字型。
- 開發測試可在 Linux 用 python arc/test_batch.py 執行，需 Pillow、Playwright、Chromium 和 PyMuPDF。測試以暫存圖模擬模型，不驗證硬體或生成品質。
