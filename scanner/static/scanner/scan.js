const scanForm = document.getElementById("scan-form");
const scanButton = document.getElementById("scan-button");
const scanSpinner = document.getElementById("scan-spinner");
const loadingMessage = document.getElementById("scan-loading-message");

let isScanning = false; // track if scan is happenning 

scanForm.addEventListener("submit", function (event) {  // prevent duplicate submissions while scanning 
    if (isScanning) {
        event.preventDefault();
        return;
    }

    isScanning = true;

    scanButton.disabled = true; // disable submit button and gives the scan progress 
    scanButton.textContent = "Please wait Scanning!";
    scanSpinner.hidden = false;
    loadingMessage.textContent = "Scan in progress. Please wait. " + "This may take a bit.";
        
});

window.addEventListener("pageshow", function () {  // reset when returning to homepage
    isScanning = false;

    scanButton.disabled = false;
    scanButton.textContent = "Scan Website";

    scanSpinner.hidden = true;
    loadingMessage.textContent = "";
});