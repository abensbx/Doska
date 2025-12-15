function disableScroll() {
    document.body.style.overflow = 'hidden';
}

function enableScroll() {
    document.body.style.overflow = 'auto';
}

const sliders = document.getElementsByClassName('background-slider');
const slides = Array.from(document.getElementsByClassName('item-slider-listing'));
const limitSlider = sliders.length * 100 - 100;
let valueSlider = 0;
const prev = document.getElementById('prev');
const next = document.getElementById('next');

if (prev != undefined && next != undefined) {
    next.addEventListener('click', function () {
        if (valueSlider < limitSlider) {
            valueSlider += 100;
            slides.forEach(function (el) {
                el.style.transform = 'translateX(-' + valueSlider + '%)';
            });
        } else {
            valueSlider = 0;
            slides.forEach(function (el) {
                el.style.transform = 'translateX(-' + valueSlider + '%)';
            });
        };
        previewList.forEach(function (p) {
            p.style.borderColor = '';
        });
        previewList[valueSlider / 100].style.borderColor = 'rgb(101, 243, 45)';
    });

    prev.addEventListener('click', function () {
        if (valueSlider == 0) {
            valueSlider = limitSlider;
            slides.forEach(function (el) {
                el.style.transform = 'translateX(-' + valueSlider + '%)';
            });
        } else {
            valueSlider -= 100;
            slides.forEach(function (el) {
                el.style.transform = 'translateX(-' + valueSlider + '%)';
            });
        };
        previewList.forEach(function (p) {
            p.style.borderColor = '';
        });
        previewList[valueSlider / 100].style.borderColor = 'rgb(101, 243, 45)';
    });
};

const previewList = Array.from(document.getElementsByClassName('previews-slider'))

if (previewList[0] != undefined) {
    previewList[0].style.borderColor = 'rgb(101, 243, 45)';
};

function previewSlider(numberPhoto) {
    previewList.forEach(function (p) {
        p.style.borderColor = '';
    });
    previewList[numberPhoto - 1].style.borderColor = 'rgb(101, 243, 45)';

    valueSlider = (numberPhoto - 1) * 100;
    slides.forEach(function (el) {
        el.style.transform = 'translateX(-' + valueSlider + '%)';
    });
};


const modalSlider = document.getElementById('slider-photos');
const listModalPhotos = Array.from(document.getElementsByClassName('modal-photo-slider'))
const prevModal = document.getElementById('prevModal')
const nextModal = document.getElementById('nextModal')

function openSlider() {
    disableScroll()
    const limitModalSlider = limitSlider / 100
    let valueModalSlider = valueSlider / 100

    modalSlider.style.display = "flex";
    listModalPhotos.forEach(function (p) {
        p.style.opacity = '0';
    });
    listModalPhotos[valueModalSlider].style.opacity = '1';

    if (nextModal != undefined && prevModal != undefined) {
        nextModal.addEventListener('click', function () {
            if (valueModalSlider < limitModalSlider) {
                valueModalSlider += 1;
                listModalPhotos.forEach(function (el) {
                    el.style.opacity = '0';
                });
                listModalPhotos[valueModalSlider].style.opacity = '1';
            } else {
                valueModalSlider = 0;
                listModalPhotos.forEach(function (el) {
                    el.style.opacity = '0';
                });
                listModalPhotos[valueModalSlider].style.opacity = '1';
            };
        });

        prevModal.addEventListener('click', function () {
            if (valueModalSlider == 0) {
                valueModalSlider = limitModalSlider;
                listModalPhotos.forEach(function (el) {
                    el.style.opacity = '0';
                });
                listModalPhotos[valueModalSlider].style.opacity = '1';
            } else {
                valueModalSlider -= 1;
                listModalPhotos.forEach(function (el) {
                    el.style.opacity = '0';
                });
                listModalPhotos[valueModalSlider].style.opacity = '1';
            };
        });
    }
};

function closeSlider() {
    enableScroll()
    modalSlider.style.display = "None";
}