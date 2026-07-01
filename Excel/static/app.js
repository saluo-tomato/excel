const fileInput = document.getElementById("fileInput");
const btnUpload = document.getElementById("btnUpload");
const btnMerge = document.getElementById("btnMerge");
const btnClear = document.getElementById("btnClear");
const status = document.getElementById("status");
const resultSection = document.getElementById("resultSection");
const btnDownload = document.getElementById("btnDownload");
const tableContainer = document.getElementById("tableContainer");
const uploadZone = document.getElementById("uploadZone");

uploadZone.onclick = function() {
    fileInput.click();
};


fileInput.onchange = function() {
    if (fileInput.files.length > 0) {
        btnUpload.disabled = false;
        document.getElementById("fileNames").innerHTML = "已选中 " + fileInput.files.length + " 个文件";
    }
};


btnUpload.onclick = function() {
    const formData = new FormData();
    for (let f of fileInput.files) {
        formData.append("files", f);
    }
    status.innerHTML = "正在上传...";
    fetch("/upload", { method: "POST", body: formData })
    .then(res => res.json())
    .then(data => {
        status.innerHTML = (data.message || data.error);
        btnMerge.disabled = false;
    });
};


btnMerge.onclick = function() {
    status.innerHTML = "正在努力合并中...";
    fetch("/merge", { method: "POST" })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            status.innerHTML = "失败了：" + data.error;
        } else {
            status.innerHTML = "全部搞定！";
            resultSection.style.display = "block";
            btnDownload.href = "/download/" + data.report_file;
            document.getElementById("summaryBar").innerHTML = "文件数：" + data.summary.文件数 + "，总行数：" + data.summary.总行数;
            
            const sheetName = Object.keys(data.preview)[0];
            const p = data.preview[sheetName];
            let h = "<table><tr>";
            for(let c of p.columns) h += "<th>"+c+"</th>";
            h += "</tr>";
            for(let r of p.rows) {
                h += "<tr>";
                for(let cell of r) h += "<td>"+(cell==null?"":cell)+"</td>";
                h += "</tr>";
            }
            h += "</table>";
            tableContainer.innerHTML = h;
        }
    });
};

btnClear.onclick = function() {
    fetch("/clear", { method: "POST" })
    .then(res => res.json())
    .then(data => {
        status.innerHTML = data.message;
        resultSection.style.display = "none";
        btnMerge.disabled = true;
        btnUpload.disabled = true;
        fileInput.value = "";
        document.getElementById("fileNames").innerHTML = "";
    });
};