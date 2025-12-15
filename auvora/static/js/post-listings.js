let currentStep = 1;
let photos = [];
let isProcessing = false;

function goToStep(step) {
    if (step === 2 && !validateStep1()) return;
    if (step === 3) updatePreview();
    
    document.querySelectorAll('.form-step').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.progress-step').forEach(s => {
        s.classList.remove('active');
        if (parseInt(s.dataset.step) < step) s.classList.add('done');
        else s.classList.remove('done');
    });
    
    document.querySelector(`.form-step[data-step="${step}"]`).classList.add('active');
    document.querySelector(`.progress-step[data-step="${step}"]`).classList.add('active');
    currentStep = step;
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function validateStep1() {
    const category = document.querySelector('input[name="category"]:checked');
    const title = document.getElementById('title').value.trim();
    const city = document.getElementById('city').value;
    const description = document.getElementById('description').value.trim();
    const negotiable = document.getElementById('negotiable').checked;
    const price = document.getElementById('price').value;
    
    if (!category) { showToast('Выберите категорию', 'error'); return false; }
    if (!title) { showToast('Введите заголовок', 'error'); return false; }
    if (!negotiable && !price) { showToast('Укажите цену или отметьте "Договорная"', 'error'); return false; }
    if (!city) { showToast('Выберите город', 'error'); return false; }
    if (!description) { showToast('Введите описание', 'error'); return false; }
    return true;
}

const cityInput = document.getElementById('cityInput');
const cityHidden = document.getElementById('city');
const cityDropdown = document.getElementById('cityDropdown');

cityInput.addEventListener('input', function() {
    const query = this.value.toLowerCase();
    if (query.length < 2) { cityDropdown.classList.remove('show'); return; }
    
    const matches = cities.filter(c => c.toLowerCase().includes(query)).slice(0, 8);
    cityDropdown.innerHTML = matches.map(c => `<div class="dropdown-item" data-city="${c}">${c}</div>`).join('');
    cityDropdown.classList.add('show');
    
    cityDropdown.querySelectorAll('.dropdown-item').forEach(item => {
        item.addEventListener('click', function() {
            cityInput.value = this.dataset.city;
            cityHidden.value = citiesData[this.dataset.city];
            cityDropdown.classList.remove('show');
        });
    });
});

document.addEventListener('click', e => {
    if (!e.target.closest('.form-group')) cityDropdown.classList.remove('show');
});

document.getElementById('negotiable').addEventListener('change', function() {
    document.getElementById('price').disabled = this.checked;
    if (this.checked) document.getElementById('price').value = '';
});

const uploadZone = document.getElementById('uploadZone');
const photoInput = document.getElementById('photoInput');
const photoGrid = document.getElementById('photoGrid');

uploadZone.onclick = function(e) {
    e.preventDefault();
    e.stopPropagation();
    photoInput.click();
};

photoInput.onchange = function() {
    if (isProcessing) return;
    isProcessing = true;
    
    const files = Array.from(this.files);
    this.value = '';
    
    let processed = 0;
    files.forEach(file => {
        if (photos.length >= 10) return;
        if (!file.type.startsWith('image/')) return;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            photos.push({ file: file, url: e.target.result });
            processed++;
            if (processed === files.length) {
                renderPhotos();
                isProcessing = false;
            }
        };
        reader.readAsDataURL(file);
    });
    
    if (files.length === 0) isProcessing = false;
};

let draggedIndex = null;

function renderPhotos() {
    photoGrid.innerHTML = photos.map((p, i) => `
        <div class="photo-item" draggable="true" data-index="${i}">
            <img src="${p.url}" alt="">
            ${i === 0 ? '<span class="badge">Главное</span>' : ''}
            <button type="button" class="delete" onclick="deletePhoto(${i})"><i class="bi bi-x"></i></button>
        </div>
    `).join('');
    
    photoGrid.querySelectorAll('.photo-item').forEach(item => {
        item.ondragstart = function(e) {
            draggedIndex = parseInt(this.dataset.index);
            this.classList.add('dragging');
        };
        item.ondragend = function() {
            this.classList.remove('dragging');
            draggedIndex = null;
        };
        item.ondragover = function(e) {
            e.preventDefault();
        };
        item.ondrop = function(e) {
            e.preventDefault();
            const toIndex = parseInt(this.dataset.index);
            if (draggedIndex !== null && draggedIndex !== toIndex) {
                const moved = photos.splice(draggedIndex, 1)[0];
                photos.splice(toIndex, 0, moved);
                renderPhotos();
            }
        };
    });
}

function deletePhoto(index) {
    photos.splice(index, 1);
    renderPhotos();
}

function updatePreview() {
    const title = document.getElementById('title').value;
    const price = document.getElementById('price').value;
    const negotiable = document.getElementById('negotiable').checked;
    const cityName = document.getElementById('cityInput').value;
    const category = document.querySelector('input[name="category"]:checked');
    
    document.getElementById('previewTitle').textContent = title;
    document.getElementById('previewPrice').textContent = negotiable ? 'Договорная' : (price ? Number(price).toLocaleString('ru-RU') + ' ₽' : '-');
    document.getElementById('previewCity').textContent = cityName;
    
    document.getElementById('detailCategory').textContent = category ? category.parentElement.querySelector('span').textContent : '-';
    document.getElementById('detailPrice').textContent = negotiable ? 'Договорная' : (price ? Number(price).toLocaleString('ru-RU') + ' ₽' : '-');
    document.getElementById('detailCity').textContent = cityName;
    document.getElementById('detailPhotos').textContent = photos.length + ' шт.';
    
    const previewImg = document.getElementById('previewImg');
    if (photos.length > 0) {
        previewImg.innerHTML = `<img src="${photos[0].url}" alt="">`;
    }
}

document.getElementById('agreement').addEventListener('change', function() {
    document.getElementById('submitBtn').disabled = !this.checked;
});

let isSubmitting = false;

document.getElementById('listingForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    if (isSubmitting) return;
    isSubmitting = true;
    
    const submitBtn = document.getElementById('submitBtn');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Отправка...';
    
    const formData = new FormData();
    
    formData.append('title', document.getElementById('title').value);
    formData.append('category', document.querySelector('input[name="category"]:checked').value);
    formData.append('city', document.getElementById('city').value);
    formData.append('address', document.getElementById('address').value);
    formData.append('price', document.getElementById('price').value);
    if (document.getElementById('negotiable').checked) {
        formData.append('is_negotiable', 'on');
    }
    formData.append('description', document.getElementById('description').value);
    formData.append('csrfmiddlewaretoken', document.querySelector('[name=csrfmiddlewaretoken]').value);
    
    photos.forEach(p => {
        formData.append('photos', p.file);
    });
    
    fetch(window.location.href, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            showToast('Объявление создано!', 'success');
            setTimeout(() => {
                window.location.href = data.redirect || '/';
            }, 500);
        } else {
            showToast(data.error || 'Ошибка', 'error');
            isSubmitting = false;
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="bi bi-check-circle"></i> Опубликовать';
        }
    })
    .catch(err => {
        showToast('Ошибка при отправке', 'error');
        isSubmitting = false;
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="bi bi-check-circle"></i> Опубликовать';
    });
});
