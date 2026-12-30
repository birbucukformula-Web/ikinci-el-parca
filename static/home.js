const strip = document.querySelector('#category-list');
const controls = document.querySelectorAll('.switchers button');
function updateControls() {
    controls[0].disabled = strip.scrollLeft < 2;
    controls[1].disabled = strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 2;
}
controls.forEach(button => button.addEventListener('click', () => {
    const width = strip.children[1].offsetLeft - strip.children[0].offsetLeft;
    strip.scrollBy({left: Number(button.dataset.step) * width * 2});
}));
strip.addEventListener('scroll', updateControls, {passive:true});
new ResizeObserver(updateControls).observe(strip);
updateControls();
