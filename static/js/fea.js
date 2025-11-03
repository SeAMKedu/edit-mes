let isFeaDone = false;
let feaOutput = {};


function feaState(state) {
    const btnCreate = document.getElementById("mfg-create");
    const btnRunFEA = document.getElementById("mfg-fea");
    const spinner = document.getElementById("fea-spinner");
    const note = document.getElementById("fea-note");

    // FEA has not been run to optimize the geometry of the support.
    if (state === -1) {
        isFeaDone = false;
        btnCreate.disabled = true;
        spinner.classList.remove("fas", "fa-fw", "fa-spinner", "fa-spin");
        note.innerHTML = "Please, run FEA before creating a new order";
    // FEA is running on the server.
    } else if (state === 0) {
        btnCreate.disabled = true;
        btnRunFEA.disabled = true;
        spinner.classList.add("fas", "fa-fw", "fa-spinner", "fa-spin");
        note.innerHTML = "Optimizing geometry...";
    // FEA is complete.
    } else if (state === 1) {
        btnCreate.disabled = false;
        btnRunFEA.disabled = false;
        spinner.classList.remove("fas", "fa-fw", "fa-spinner", "fa-spin");
        note.innerHTML = "";
    }
};


async function getSupportImage() {
    const img = document.getElementById("img-support");
    const url = `${baseURL}/api/fea/image`;

    const response = await fetch(url, {cache: "no-cache"});
    const responseData = await response.blob();
    const statusCode = response.status;

    if (statusCode === 200) {
        img.src = URL.createObjectURL(responseData);
    };
};


function onFeaResult(responseData) {
    feaOutput = responseData;
    getSupportImage();
    feaState(1);
};


async function feaPOST() {
    const supportD1 = document.getElementById("support-d1");
    const supportD2 = document.getElementById("support-d2");
    const supportD3 = document.getElementById("support-d3");
    const supportF = document.getElementById("support-f");

    let feaInputs = {
        d1: parseInt(supportD1.value),
        d2: parseInt(supportD2.value),
        d3: parseInt(supportD3.value),
        f: parseInt(supportF.value),
    };
    feaState(-1);
    sendRequest(apis.fea, "POST", feaInputs, onFeaResult);
    feaState(0);
};