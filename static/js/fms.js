//----------------------------------------------------------------------------
// HTTP Requests
//----------------------------------------------------------------------------
async function fmsSubprgPOST() {
    const fmsDevice = document.getElementById("fms-device");
    const subprgCrane = document.getElementById("fms-crane-subprg");
    const subprgLStat = document.getElementById("fms-lstat-subprg");
    const subprgMCent = document.getElementById("fms-mcent-subprg");
    const subprgRobot = document.getElementById("fms-robot-subprg");
    const fmsShelfPos = document.getElementById("fms-shelf-pos");

    let callback = null;
    let params = {};
    let selectedSubprg;
    let shelfPos;

    if (fmsDevice.value === "crane") {
        selectedSubprg = subprgCrane.options[subprgCrane.selectedIndex].text;
        if (selectedSubprg === "FromShelf" || selectedSubprg === "ToShelf") {
            callback = fmsInventoryGET;
            shelfPos = parseInt(fmsShelfPos.value);
            params = {
                position: shelfPos,
            };
        }
    } else if (fmsDevice.value === "lstat") {
        selectedSubprg = subprgLStat.options[subprgLStat.selectedIndex].text;
    } else if (fmsDevice.value === "mcent") {
        selectedSubprg = subprgMCent.options[subprgMCent.selectedIndex].text;
    } else if (fmsDevice.value === "robot") {
        selectedSubprg = subprgRobot.options[subprgRobot.selectedIndex].text;
    }

    let requestBody = {
        order_id: 0,
        step_num: 0,
        device: fmsDevice.value,
        subprg: selectedSubprg,
        params: params
    };

    sendRequest("/api/fms", "POST", requestBody, callback);
};


async function fmsInventoryGET() {
    sendRequest("/api/fms", "GET", {}, updateInventory);
}

//----------------------------------------------------------------------------
// Callback functions on HTML response
//----------------------------------------------------------------------------
function updateInventory(responseData) {
    const positions = document.getElementsByClassName("fms-inv");
    
    let inventory = responseData.message.split(",");
    let i, pos, tableCell;

    // Show empty shelf position as green.
    for (i = 0; i < positions.length; i++) {
        tableCell = positions[i];
        tableCell.style.backgroundColor = "green";
    }
    // Show occupied shelf positions as red.
    for (i = 0; i < inventory.length; i++) {
        pos = inventory[i];
        tableCell = document.getElementById(`fms-inv-${pos}`);
        tableCell.style.backgroundColor = "red";
    }
};

//----------------------------------------------------------------------------
// Utility functions
//----------------------------------------------------------------------------
function onSelectDevice(value) {
    const subprgCrane = document.getElementById("fms-crane-subprg");
    const subprgLStat = document.getElementById("fms-lstat-subprg");
    const subprgMCent = document.getElementById("fms-mcent-subprg");
    const subprgRobot = document.getElementById("fms-robot-subprg");
    
    // Hide subprogram divs.
    subprgCrane.style.display = "none";
    subprgLStat.style.display = "none";
    subprgMCent.style.display = "none";
    subprgRobot.style.display = "none";
    
    // Show only the subprograms of the selected device.
    if (value === "crane") {
        subprgCrane.style.display = "block";
    } else if (value === "lstat") {
        subprgLStat.style.display = "block";
    } else if (value === "mcent") {
        subprgMCent.style.display = "block";
    } else if (value === "robot") {
        subprgRobot.style.display = "block";
    }
};


function onCraneSubprg(value) {
    const shelfPos = document.getElementById("fms-shelf-pos");

    // Shelf position is available for 'FromShelf' and 'ToShelf' subprograms.
    if (value === "4" || value === "8") {
        shelfPos.disabled = false;
    } else {
        shelfPos.disabled = true;
    }
};