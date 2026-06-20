document.addEventListener("DOMContentLoaded",()=>{

const alerts=document.querySelectorAll(".card");

alerts.forEach(alert=>{

alert.addEventListener("click",()=>{

alert.style.background="#e6fff7";

});

});

});