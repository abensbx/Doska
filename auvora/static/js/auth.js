var loginBar = document.getElementById('loginBar');
var registerBar = document.getElementById('registerBar');
var cursorBar = document.getElementById('cursorBar');
const registerFrame = document.getElementById('registerFrame');
const loginFrame = document.getElementById('loginFrame');

loginBar.addEventListener('click', () => {
    loginBar.classList.add("focus");
    registerBar.classList.remove("focus");
    cursorBar.style.animation = 'cursorToLogin ease-out 0.4s forwards';
    registerFrame.style.transform = "translateX(-100%)";
    loginFrame.style.transform = "translateX(-100%)";
});

registerBar.addEventListener('click', () => {
    registerBar.classList.add("focus");
    loginBar.classList.remove("focus");
    cursorBar.style.animation = "cursorToReg ease-out 0.4s forwards";
    registerFrame.style.transform = "translateX(0)";
    loginFrame.style.transform = "translateX(0)";
});


const loginPassBut = document.getElementById('loginPassBut');
const loginMailBut = document.getElementById('loginMailBut');
const authCon = document.getElementById('authCon');
const loginCon = document.getElementById('loginCon');
const loginPass = document.getElementById('loginPass');
const loginMail = document.getElementById('loginMail');
const backToAuth = Array.from(document.getElementsByClassName("back-to-auth"));

backToAuth.forEach(el => {
    el.addEventListener('click', () => {
        authCon.style.transform = "translateY(0%)";
        loginCon.style.transform = "translateY(0%)";
    });
});

loginPassBut.addEventListener('click', () => {
    authCon.style.transform = "translateY(-100%)";
    loginCon.style.transform = "translateY(-100%)";
    loginPass.style.transform = "translateX(0%)";
    loginMail.style.transform = "translateX(0%)";
});

loginMailBut.addEventListener('click', () => {
    authCon.style.transform = "translateY(-100%)";
    loginCon.style.transform = "translateY(-100%)";
    loginPass.style.transform = "translateX(-100%)";
    loginMail.style.transform = "translateX(-100%)";
});