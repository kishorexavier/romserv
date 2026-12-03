function changeImage(element) {
    // Get main image
    const mainImage = document.getElementById("mainImage");

    // Change main image source
    mainImage.src = element.src;

    // Remove active class from all thumbnails
    const thumbnails = document.querySelectorAll(".thumb");
    thumbnails.forEach(thumb => {
        thumb.classList.remove("active");
    });

    // Add active class to clicked thumbnail
    element.classList.add("active");
}