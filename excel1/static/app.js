
const uploadZone = document.getElementById("uploadZone");
const fileInput = document.getElementById("fileInput");
const btnUpload = document.getElementById("btnUpload");
const fileList = document.getElementById("fileList");
const btnMerge = document.getElementById("btnMerge");
const btnClear = document.getElementById("btnClear");
const statusDiv = document.getElementById("status");
const resultSection = document.getElementById("resultSection");
const summaryBar = document.getElementById("summaryBar");
const btnDownload = document.getElementById("btnDownload");
const tabsContainer = document.getElementById("tabs");
const tableContainer = document.getElementById("tableContainer");

let selectedFiles = [];
let reportData = null;

uploadZone.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", (e) => {
    addFiles(e.target.files);
});

uploadZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadZone.classList.add("dragover");
});

uploadZone.addEventListener("dragleave", () => {
    uploadZone.classList.remove("dragover");
});

uploadZone.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadZone.classList.remove("dragover");
    addFiles(e.dataTransfer.files);
});

function addFiles(fileListInput) {
    for (const file of fileListInput) {
        if (file.name.endsWith(".xlsx") || file.name.endsWith(".xls")) {
            if (!selectedFiles.some((f) => f.name === file.name && f.size === file.size)) {
                selectedFiles.push(file);
            }
        }
    }
    renderFileList();
    btnUpload.disabled = selectedFiles.length === 0;
}

function renderFileList() {
    fileList.innerHTML = "";
    selectedFiles.forEach((file, index) => {
        const div = document.createElement("div");
        div.className = "file-item";
        div.innerHTML = `
            <span class="name">📄 ${file.name}</span>
            <span class="size">${formatSize(file.size)}</span>
            <span class="remove" data-index="${index}">✕</span>
        `;
        fileList.appendChild(div);
    });

    fileList.querySelectorAll(".remove").forEach((btn) => {
        btn.addEventListener("click", (e) => {
            const idx = parseInt(e.target.dataset.index);
            selectedFiles.splice(idx, 1);
            renderFileList();
            btnUpload.disabled = selectedFiles.length === 0;
        });
    });
}

function formatSize(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
}


btnUpload.addEventListener("click", async () => {
    if (selectedFiles.length === 0) return;

    const formData = new FormData();
    selectedFiles.forEach((file) => formData.append("files", file));

    setStatus("loading", "正在上传文件...");
    btnUpload.disabled = true;

    try {
        const resp = await fetch("/upload", { method: "POST", body: formData });
        const data = await resp.json();

        if (resp.ok) {
            setStatus("success", data.message);
            selectedFiles = [];
            renderFileList();
            btnUpload.disabled = true;
            btnMerge.disabled = false;
        } else {
            setStatus("error", data.error || "上传失败");
        }
    } catch (err) {
        setStatus("error", "上传出错: " + err.message);
    }
});


btnMerge.addEventListener("click", async () => {
    setStatus("loading", "正在合并与统计，请稍候...");
    btnMerge.disabled = true;

    try {
        const resp = await fetch("/merge", { method: "POST" });
        const data = await resp.json();

        if (resp.ok) {
            setStatus("success", data.message);
            reportData = data;
            renderResults(data);
        } else {
            setStatus("error", data.error || "合并失败");
        }
    } catch (err) {
        setStatus("error", "处理出错: " + err.message);
    } finally {
        btnMerge.disabled = false;
    }
});


btnClear.addEventListener("click", async () => {
    if (!confirm("确定要清空所有已上传文件和生成的报告吗？")) return;

    try {
        const resp = await fetch("/clear", { method: "POST" });
        const data = await resp.json();
        setStatus("success", data.message);
        btnMerge.disabled = true;
        resultSection.style.display = "none";
    } catch (err) {
        setStatus("error", "清空失败: " + err.message);
    }
});


function renderResults(data) {
    resultSection.style.display = "block";

    const s = data.summary;
    summaryBar.innerHTML = `
        <div class="summary-item">
            <div class="number">${s["文件数"]}</div>
            <div class="label">合并文件数</div>
        </div>
        <div class="summary-item">
            <div class="number">${s["总行数"]}</div>
            <div class="label">总数据行数</div>
        </div>
        <div class="summary-item">
            <div class="number">${s["Sheet数"]}</div>
            <div class="label">统计维度</div>
        </div>
    `;

    btnDownload.href = `/download/${data.report_file}`;

    const sheetNames = Object.keys(data.preview);
    tabsContainer.innerHTML = "";
    tableContainer.innerHTML = "";

    sheetNames.forEach((name, index) => {
        const btn = document.createElement("button");
        btn.className = "tab" + (index === 0 ? " active" : "");
        btn.textContent = name;
        btn.addEventListener("click", () => {
            tabsContainer.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
            btn.classList.add("active");
            renderTable(data.preview[name]);
        });
        tabsContainer.appendChild(btn);
    });

    if (sheetNames.length > 0) {
        renderTable(data.preview[sheetNames[0]]);
    }

    resultSection.scrollIntoView({ behavior: "smooth" });
}

function renderTable(sheetData) {
    const { columns, rows, total_rows } = sheetData;

    let html = '<table class="data-table"><thead><tr>';
    columns.forEach((col) => {
        html += `<th>${escapeHtml(String(col))}</th>`;
    });
    html += "</tr></thead><tbody>";

    rows.forEach((row) => {
        html += "<tr>";
        row.forEach((cell) => {
            const val = cell === null || cell === undefined ? "" : String(cell);
            html += `<td title="${escapeHtml(val)}">${escapeHtml(val)}</td>`;
        });
        html += "</tr>";
    });

    html += "</tbody></table>";

    if (total_rows > rows.length) {
        html += `<p style="padding:8px;color:#888;font-size:0.85rem;">显示前 ${rows.length} 行，共 ${total_rows} 行（完整数据请下载Excel查看）</p>`;
    }

    tableContainer.innerHTML = html;
}


function setStatus(type, message) {
    statusDiv.className = "status " + type;
    statusDiv.textContent = message;
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}


(async () => {
    try {
        const resp = await fetch("/files");
        const data = await resp.json();
        if (data.count > 0) {
            btnMerge.disabled = false;
            setStatus("success", `已检测到 ${data.count} 个已上传文件，可以直接合并`);
        }
    } catch (e) {
        
    }
})();
