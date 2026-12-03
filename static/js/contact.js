/* LOAD SAVED THEME */
window.onload = function(){
  const saved = localStorage.getItem("theme") || "dark";
  applyTheme(saved);
}

/* SET THEME */
function setTheme(mode){
  localStorage.setItem("theme", mode);
  applyTheme(mode);
}

/* APPLY THEME + ACTIVE BUTTON */
function applyTheme(mode){
  const body = document.body;
  const buttons = document.querySelectorAll(".theme-btn");

  if(mode === "light"){
    body.classList.add("light");
  } else {
    body.classList.remove("light");
  }

  buttons.forEach(btn => btn.classList.remove("active"));

  if(mode === "light"){
    buttons[0].classList.add("active");
  } else {
    buttons[1].classList.add("active");
  }
}

/* RIPPLE EFFECT */
function ripple(e){
  const btn = e.currentTarget;
  const circle = document.createElement("span");
  const diameter = Math.max(btn.clientWidth, btn.clientHeight);

  circle.style.width = circle.style.height = diameter + "px";
  circle.style.left = e.offsetX - diameter / 2 + "px";
  circle.style.top = e.offsetY - diameter / 2 + "px";

  btn.appendChild(circle);

  setTimeout(()=>circle.remove(),600);
}