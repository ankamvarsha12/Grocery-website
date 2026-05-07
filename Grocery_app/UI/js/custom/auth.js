var authApiUrl = 'http://127.0.0.1:5000/login';
var authCheckApiUrl = 'http://127.0.0.1:5000/auth-check';
var logoutApiUrl = 'http://127.0.0.1:5000/logout';

function getAuthToken() {
    return localStorage.getItem('authToken');
}

function setAuthToken(token) {
    localStorage.setItem('authToken', token);
}

function clearAuthToken() {
    localStorage.removeItem('authToken');
}

function setupAuthHeaders() {
    var token = getAuthToken();
    if (token) {
        $.ajaxSetup({
            headers: {
                Authorization: 'Bearer ' + token
            }
        });
    }
}

function redirectToLogin() {
    if (!window.location.pathname.endsWith('login.html')) {
        window.location.href = 'login.html';
    }
}

function redirectToHome() {
    window.location.href = 'index.html';
}

function logoutUser() {
    var token = getAuthToken();
    if (token) {
        $.ajax({
            type: 'POST',
            url: logoutApiUrl
        }).always(function () {
            clearAuthToken();
            redirectToLogin();
        });
    } else {
        clearAuthToken();
        redirectToLogin();
    }
}

function initLogoutButton() {
    $('#logoutButton').on('click', function (e) {
        e.preventDefault();
        logoutUser();
    });
}

function showAuthenticatedHeader() {
    if ($('#logoutButton').length) {
        $('#logoutButton').show();
    }
}

function checkAuthenticatedPage() {
    var path = window.location.pathname;
    var page = path.substring(path.lastIndexOf('/') + 1);

    if (page === '' || page === 'index.html' || page === 'manage-product.html' || page === 'order.html') {
        var token = getAuthToken();
        if (!token) {
            redirectToLogin();
            return;
        }
        setupAuthHeaders();
        $.ajax({
            url: authCheckApiUrl,
            method: 'GET'
        }).fail(function () {
            clearAuthToken();
            redirectToLogin();
        });
    } else if (page === 'login.html') {
        if (getAuthToken()) {
            redirectToHome();
        }
    }
}

$(function () {
    setupAuthHeaders();
    initLogoutButton();
    checkAuthenticatedPage();
    showAuthenticatedHeader();
});
