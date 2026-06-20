document.addEventListener("DOMContentLoaded",()=>{

console.log("Dashboard Loaded");

const cards=document.querySelectorAll(".stat-card");

cards.forEach(card=>{

card.addEventListener("mouseenter",()=>{

card.style.transform="translateY(-5px)";
card.style.transition=".3s";

});

card.addEventListener("mouseleave",()=>{

card.style.transform="translateY(0px)";

});

});

});