// // WAIT until page loads
// document.addEventListener("DOMContentLoaded", function(){

//     let slides = document.querySelectorAll(".slide");
//     let current = 0;

//     function showSlide(index){
//         slides.forEach(s => s.classList.remove("active"));
//         slides[index].classList.add("active");
//     }

//     // MAKE FUNCTIONS GLOBAL (important)
//     window.nextSlide = function(){
//         current = (current + 1) % slides.length;
//         showSlide(current);
//     }

//     window.prevSlide = function(){
//         current = (current - 1 + slides.length) % slides.length;
//         showSlide(current);
//     }

//     // AUTO SLIDE
//     setInterval(window.nextSlide, 2000);

// });
// WAIT until page loads
// slide image+nav dots

document.addEventListener("DOMContentLoaded", function(){

    let slides = document.querySelectorAll(".slide");
    let dots = document.querySelectorAll(".dot"); // ✅ NEW
    let current = 0;

    function showSlide(index){
        slides.forEach((s, i) => {
            s.classList.remove("active");

            // ✅ update dots also
            if(dots[i]){
                dots[i].classList.remove("active");
            }
        });

        slides[index].classList.add("active");

        if(dots[index]){
            dots[index].classList.add("active");
        }

        current = index;
    }

    // MAKE FUNCTIONS GLOBAL
    window.nextSlide = function(){
        let index = (current + 1) % slides.length;
        showSlide(index);
    }

    window.prevSlide = function(){
        let index = (current - 1 + slides.length) % slides.length;
        showSlide(index);
    }

    // ✅ CLICK DOT FUNCTION
    window.goToSlide = function(index){
        showSlide(index);
    }

    // AUTO SLIDE
    setInterval(window.nextSlide, 5000);

});
// slde image+nav dot end

window.onload = function(){
    const loader = document.getElementById("loader");

    if(loader){
        loader.style.display = "none";
    }
};

const toggleBtn = document.getElementById("togglePricing");
const panel = document.getElementById("pricingPanel");
const closeBtn = document.getElementById("closePricing");

/* OPEN */
toggleBtn.onclick = () => {
    panel.style.display = "flex";
};

/* CLOSE */
closeBtn.onclick = () => {
    panel.style.display = "none";
};

/* PLAN SELECT */
function selectPlan(plan) {
    console.log("Selected:", plan);

    // Django example
    // window.location.href = `/choose-plan/${plan}/`;
}


// beolow index

window.addEventListener("DOMContentLoaded", () => {

    const wrapper = document.getElementById("wrapper");
    const track = document.getElementById("track");

    let speed = 0.5;
    let pause = false;
    let direction = 1; // 1 = right, -1 = left

    function autoScroll() {

        if (!pause) {
            wrapper.scrollLeft += speed * direction;

            // When reaching end → reverse
            if (wrapper.scrollLeft + wrapper.clientWidth >= track.scrollWidth) {
                direction = -1;
            }

            // When reaching start → reverse
            if (wrapper.scrollLeft <= 0) {
                direction = 1;
            }
        }

        requestAnimationFrame(autoScroll);
    }

    autoScroll();

    /* Pause on hover */
    wrapper.addEventListener("mouseenter", () => pause = true);
    wrapper.addEventListener("mouseleave", () => pause = false);

});

// testmonial
