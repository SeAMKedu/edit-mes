const baseURL = `${window.location.origin}`;

/**
 * Send a HTTP request.
 * @param {string} endpoint Endpoint of the URL
 * @param {string} method PUT/GET/PATCH/DELETE 
 * @param {object} body Request body
 * @param {Function} callback Function to call on response 
 */
async function sendRequest(endpoint, method, body, callback) {
    let resource = `${baseURL}${endpoint}`;
    let options = {
        method: method,
        headers: {"Content-Type": "application/json; charset=utf-8"},
        body: JSON.stringify(body),
    };
    if (method === "GET") {
        delete options["body"];
    };
    try {
        const response = await fetch(resource, options);
        const responseData = await response.json();
        const statusCode = response.status

        if (statusCode === 200) {
            callback(responseData);
        } else {
            showAlert(statusCode, responseData);
        }
    } catch (error) {
        console.log(error);
    };
};


function showAlert(statusCode, responseData, path=null) {
    if (path === null) {
        path = window.location.pathname.replace("/web/", "");
    };
    const alertElem = document.getElementById(`${path}-alert`);
    const alertIcon = document.getElementById(`${path}-alert-icon`);
    const alertInfo = document.getElementById(`${path}-alert-info`);

    // Make the alert box visible.
    alertElem.style = "display: block;";
    alertElem.classList = [];
    alertElem.classList.add("alert", "alert-dismissible");
    // Set the classes of the icon.
    alertIcon.classList = [];
    alertIcon.classList.add("fas", "fa-fw", "fa-lg");
    // Show the alert message.
    console.log(responseData);
    console.log(typeof responseData.detail);
    if (Array.isArray(responseData.detail)) {
        alertInfo.innerHTML = `${statusCode}: ${responseData.detail[0].msg}`;
    } else {
        alertInfo.innerHTML = `${statusCode}: ${responseData.detail}`;
    }
    
    if (statusCode === 200) {
        alertElem.classList.add("alert-success");
        alertIcon.classList.add("fa-check-circle");
    } else {
        alertElem.classList.add("alert-danger");
        alertIcon.classList.add("fa-exclamation-circle");
    };
};


function showDocLinks() {
    const topnav = document.getElementById("topnav");

    if (topnav.className === "topnav") {
        topnav.className += " responsive";
    } else {
        topnav.className = "topnav";
    }
};