console.log("DreamOS loaded!");

function showWindow(windowId) {
    const windows = document.querySelectorAll(".window");

    windows.forEach(function(window) {
        window.style.display = "none";
    });

    const selectedWindow = document.getElementById(windowId);
    selectedWindow.style.display = "block";
}