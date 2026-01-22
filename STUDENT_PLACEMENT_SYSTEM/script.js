const navbarMenu = document.querySelector(".navbar .links");
const menuBtn = document.querySelector(".from-popup .close-btn");
const hideMenuBtn = navbarMenu.querySelector(".from-popup .close-btn");
const showPopupbtn = document.querySelector(".login-btn");
const fromPopup = document.querySelector(".from-popup");
const hidePopupbtn = document.querySelector(".from-popup .close-btn");

const loginSignupLink = document.querySelectorAll(".from-box .bottom-link a");

//show mobile menu 
menuBtn.addEventListener("click",() => {
    navbarMenu.classList.toogle("show-menu");
});

//show from popup
showPopupbtn.addEventListener("click", () => {
    document.body.classList.toggle("show-popup");
});

//Hide from popup
hidePopupbtn.addEventListener("click", () => showPopupbtn.click());

loginSignupLink.forEach(link => {
    link.addEventListener("click", (e) => {
        e.preventDefault();
        fromPopup.classList[link.id === "signup-link" ? 'add' : 'remove']("show-signup");
    });
});

//Toggle the visibility of a dropdown menu 



document.querySelector(".sidebar-toogle").addEventListener("click", () => {
    document.querySelector(".sidebar").classList.toggle("collapsed");
});