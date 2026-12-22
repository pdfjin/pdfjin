// Background Service Worker for PDFjin Extension

function handleAuthSync(request, sendResponse) {
    if (request && request.action === "syncToken" && request.token) {
        chrome.storage.local.set({
            'pdfjin_token': request.token,
            'pdfjin_plan': request.plan || 'pro'
        }, () => {
            sendResponse({ success: true });
        });
        return true;
    }
    return false;
}

// Listen for internal messages from content.js
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (sender.url && (sender.url.includes("pdfjin.com") || sender.url.includes("localhost"))) {
        return handleAuthSync(request, sendResponse);
    }
    return false;
});

// Listen for external messages from the main website
chrome.runtime.onMessageExternal.addListener((request, sender, sendResponse) => {
    if (sender.url && (sender.url.includes("pdfjin.com") || sender.url.includes("localhost"))) {
        return handleAuthSync(request, sendResponse);
    }
    return false;
});
