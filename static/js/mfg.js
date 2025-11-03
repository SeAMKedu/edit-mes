// Each number in the phone's part number corresponds to certain color.
const coverColors = {'2': 'Black', '3': 'Blue', '4': 'Gray', '5': 'Red'};
const boardColors = {'1': 'Green', '3': 'Blue', '5': 'Red'};
const fuseColors = {'0': 'Empty', '1': 'Normal', '3': 'Blue', '5': 'Red'};

let mfgProduct = "";

//----------------------------------------------------------------------------
// HTTP Requests
//----------------------------------------------------------------------------
async function orderPOST() {
    const orderName = document.getElementById("mfg-new-name");
    const inputQty = document.getElementById("input-qty");
    let partnum, productData;

    if (mfgProduct === products.phone.name) {
        partnum = document.getElementById("pno-phone").innerHTML;
        productData = {
            name: products.phone.name,
            params: {
                cover_color: coverColors[partnum[0]],
                board_color: boardColors[partnum[1]],
                fuseL_color: fuseColors[partnum[2]],
                fuseR_color: fuseColors[partnum[3]],
            },
            workcycle: products.phone.workcycle,
            partnum: parseInt(partnum),
        };
    
    } else if (mfgProduct === products.support.name) {
        productData = {
            name: products.support.name,
            params: feaOutput,
            workcycle: products.support.workcycle,
            partnum: 70000,
        };
    };

    let requestBody = {
        name: orderName.innerHTML,
        product: productData.name,
        partnum: productData.partnum,
        params: JSON.stringify(productData.params),
        qty_todo: parseInt(inputQty.value),
        workcycle: productData.workcycle,
    };
    sendRequest(apis.mfg, "POST", requestBody, reloadPage);
};

async function ordersGET() {
    sendRequest(apis.mfg, "GET", {}, populateTable);
};

async function orderPATCH() {
    const orderId = parseInt(document.getElementById("mfg-order-id").innerHTML);
    const endpoint = `${apis.mfg}/${orderId}`;
    let requestBody = {
        status: mfg.status.running
    };
    sendRequest(endpoint, "PATCH", requestBody, reloadPage);
};

async function orderDELETE() {
    const orderId = document.getElementById("mfg-order-id").innerHTML;
    const endpoint = `${apis.mfg}/${orderId}`;
    sendRequest(endpoint, "DELETE", {}, reloadPage);
};

//----------------------------------------------------------------------------
// Callback functions on HTML response
//----------------------------------------------------------------------------
function reloadPage(responseData) {
    setTimeout(() => window.location.reload(), 10);
};

function populateTable(responseData) {
    const orderName = document.getElementById("mfg-new-name");
    const table = document.getElementById("mfg-table");
    let tableBody = table.tBodies[0];
    let orders = responseData.reverse();
    let i, j, order, rowValues, tableCell, tableRow;
    let orderIDs = [];
    let maxId, newId;

    for (i = 0; i < orders.length; i++) {
        order = orders[i];
        orderIDs.push(order.id);
        rowValues = [];
        rowValues.push(
            null,
            order.id,
            order.name,
            order.product,
            order.created_at,
            order.started_at,
            order.finished_at,
            `${order.qty_done}/${order.qty_todo}`,
            `${order.steps_done}/${order.steps_todo}`,
            order.status
        );
        // Write the values of the table row.
        tableRow = tableBody.insertRow(tableBody.rows.length);
        for (j = 0; j < rowValues.length; j++) {
            tableCell = tableRow.insertCell(j);
            tableCell.innerHTML = rowValues[j];
        };
        // Add button
        createButton(tableRow, 0, "#mfg-actions", onOpenOrderActions, order);
        // Set the background color of the table row.
        switch (order.status) {
            case mfg.status.pending:
                tableRow.classList.add("table-secondary");
                break;
            case mfg.status.queued:
                tableRow.classList.add("table-warning");
                break;
            case mfg.status.running:
                tableRow.classList.add("table-primary");
                break;
            case mfg.status.finished:
                tableRow.classList.add("table-success");
                break;
            case mfg.status.error:
                tableRow.classList.add("table-danger");
                break;
        }
    };
    // Set the name of the new manufacturing order.
    (orderIDs.length === 0) ? maxId = 0: maxId = Math.max.apply(null, orderIDs);
    newId = maxId + 1;
    orderName.innerHTML = `MO-${newId.toString().padStart(6, "0")}`;
};

//----------------------------------------------------------------------------
// Utility functions
//----------------------------------------------------------------------------
/**
 * Create a button on the HTML table.
 * @param {HTMLTableRowElement} row Row element.
 * @param {number} index Index of the table cell.
 * @param {string} target Bootstrap modal to open on button click.
 * @param {Function} onclick Callback function on button click.
 * @param {object} orderData Manufacturing order data.
 */
function createButton(row, index, target, onclick, orderData) {
    // Create a button element and set its attributes.
    const button = document.createElement("button");
    button.type = "button";
    button.innerHTML = "Open";
    button.classList.add("btn", "btn-info");
    button.setAttribute("data-bs-toggle", "modal");
    button.setAttribute("data-bs-target", target);
    button.setAttribute("name", "mfg-modals");
    // Add the button to a table cell.
    let cell = row.cells[index];
    cell.appendChild(button);
    button.addEventListener("click", function(event) {
        onclick(orderData);
    });
};


function onOpenOrderActions(order) {
    document.getElementById("mfg-order-id").innerHTML = order.id;
    document.getElementById("mfg-order-name").innerHTML = order.name;
    document.getElementById("mfg-order-status").innerHTML = order.status;

    const buttonStart = document.getElementById("mfg-start");
    const buttonDelete = document.getElementById("mfg-delete");
    const envSwitch = document.getElementById("mfg-end")

    buttonStart.disabled = false;
    buttonDelete.disabled = false;
    if (order.status === mfg.status.running || order.status === mfg.status.queued) {
        buttonStart.disabled = true;
    } else if (order.status === mfg.status.finished) {
        buttonStart.disabled = true;
        envSwitch.disabled = true;
    }
};


function orderReset() {
    document.getElementById("img-phone").src = "/static/img/phones/21000.png";
    document.getElementById("pno-phone").innerHTML = "21000";

    document.getElementById("support-d1").value = 50;
    document.getElementById("support-d2").value = 50;
    document.getElementById("support-d3").value = 50;
    document.getElementById("support-f").value = 10;
    document.getElementById("img-support").src = "/static/img/70000.png";
    feaState(-1);

    document.getElementById("input-qty").value = 1;
};


function qtyMinus() {
    const input = document.getElementById("input-qty");
    let quantity = parseInt(input.value);
    if (quantity > 1) { quantity -= 1; }
    input.value = quantity;
};


function qtyPlus() {
    const input = document.getElementById("input-qty");
    let quantity = parseInt(input.value);
    if (quantity < 99) { quantity += 1; }
    input.value = quantity;
};


function setCharAt(str, index, num) {
    if (index > str.length-1) return str;
    return `${str.substring(0, index)}${num}${str.substring(index+1)}`
};


function setPhone(index, colorId) {
    const img = document.getElementById("img-phone");
    const pno = document.getElementById("pno-phone");
    pno.innerHTML = setCharAt(pno.innerHTML, index, colorId);
    img.src = `/static/img/phones/${pno.innerHTML}.png`;
};


function setCover(colorId) { setPhone(0, colorId) };


function setBoard(colorId) { setPhone(1, colorId) };


function setFuseL(colorId) { setPhone(2, colorId)};


function setFuseR(colorId) { setPhone(3, colorId)};


function showProductTab(event, tabId) {
    const tabcontents = document.getElementsByClassName("tabcontent");
    const tablinks = document.getElementsByClassName("tablink");
    let i;

    for (i = 0; i < tabcontents.length; i++) {
        tabcontents[i].style.display = "none";
        tablinks[i].className = tablinks[i].className.replace(" active", "");
    };

    document.getElementById(tabId).style.display = "block";
    event.currentTarget.className += " active";

    feaState(1);
    if (tabId === "tab-phone") {
        mfgProduct = products.phone.name;
    } else if (tabId === "tab-support") {
        mfgProduct = products.support.name;
        if (isFeaDone === false) {
            feaState(-1);
        }
    }
};