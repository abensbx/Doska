document.addEventListener('DOMContentLoaded', function() {
    let currentStep = 1;
    const totalSteps = 3;
    let uploadedPhotos = [];
    let formData = {};

    const form = document.getElementById('createListingForm');
    const steps = document.querySelectorAll('.form-step');
    const progressSteps = document.querySelectorAll('.progress-step');
    
    const step1Next = document.getElementById('step1Next');
    const step2Back = document.getElementById('step2Back');
    const step2Next = document.getElementById('step2Next');
    const step3Back = document.getElementById('step3Back');
    const publishBtn = document.getElementById('publishBtn');
    
    const categorySelect = document.getElementById('categorySelect');
    const titleInput = document.getElementById('titleInput');
    const priceInput = document.getElementById('priceInput');
    const negotiableCheck = document.getElementById('negotiableCheck');
    const cityAutocomplete = document.getElementById('cityAutocomplete');
    const citySelect = document.getElementById('citySelect');
    const addressInput = document.getElementById('addressInput');
    const descriptionEditor = document.getElementById('descriptionEditor');
    const descriptionTextarea = document.getElementById('descriptionTextarea');
    
    const uploadZone = document.getElementById('uploadZone');
    const photoInput = document.getElementById('photoInput');
    const photoGrid = document.getElementById('photoGrid');
    
    const agreementCheck = document.getElementById('agreementCheck');

    loadDraft();

    negotiableCheck.addEventListener('change', function() {
        priceInput.disabled = this.checked;
        if (this.checked) {
            priceInput.value = '';
        }
    });

    let cityTimeout;
    cityAutocomplete.addEventListener('input', function() {
        clearTimeout(cityTimeout);
        const query = this.value.toLowerCase();
        
        if (query.length < 2) {
            document.getElementById('cityDropdown').classList.remove('show');
            return;
        }

        cityTimeout = setTimeout(() => {
            const options = Array.from(citySelect.options);
            const matches = options.filter(opt => 
                opt.text.toLowerCase().includes(query) && opt.value
            ).slice(0, 10);

            const dropdown = document.getElementById('cityDropdown');
            dropdown.innerHTML = '';
            
            matches.forEach(opt => {
                const item = document.createElement('div');
                item.className = 'autocomplete-item';
                item.textContent = opt.text;
                item.addEventListener('click', () => {
                    cityAutocomplete.value = opt.text;
                    citySelect.value = opt.value;
                    dropdown.classList.remove('show');
                });
                dropdown.appendChild(item);
            });

            dropdown.classList.add('show');
        }, 300);
    });

    document.getElementById('myCity')?.addEventListener('click', function() {
        cityAutocomplete.focus();
    });

    const editorButtons = document.querySelectorAll('.editor-btn');
    editorButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const command = this.dataset.command;
            document.execCommand(command, false, null);
            descriptionEditor.focus();
        });
    });

    descriptionEditor.addEventListener('input', function() {
        descriptionTextarea.value = this.innerHTML;
    });

    step1Next.addEventListener('click', function() {
        if (validateStep1()) {
            saveStep1Data();
            saveDraft();
            goToStep(2);
        }
    });

    uploadZone.addEventListener('click', () => photoInput.click());

    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-over');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('drag-over');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-over');
        handleFiles(e.dataTransfer.files);
    });

    photoInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });

    function handleFiles(files) {
        const maxFiles = 10;
        const maxSize = 10 * 1024 * 1024;

        Array.from(files).forEach(file => {
            if (uploadedPhotos.length >= maxFiles) {
                alert(`Максимум ${maxFiles} фотографий`);
                return;
            }

            if (!file.type.startsWith('image/')) {
                alert('Можно загружать только изображения');
                return;
            }

            if (file.size > maxSize) {
                alert('Размер файла не должен превышать 10 МБ');
                return;
            }

            const reader = new FileReader();
            reader.onload = (e) => {
                uploadedPhotos.push({
                    file: file,
                    url: e.target.result,
                    id: Date.now() + Math.random()
                });
                renderPhotoGrid();
            };
            reader.readAsDataURL(file);
        });
    }

    function renderPhotoGrid() {
        photoGrid.innerHTML = '';
        
        uploadedPhotos.forEach((photo, index) => {
            const item = document.createElement('div');
            item.className = 'photo-item';
            item.draggable = true;
            item.dataset.index = index;
            
            if (index === 0) {
                item.classList.add('main-photo');
            }

            item.innerHTML = `
                <img src="${photo.url}" alt="Photo ${index + 1}">
                ${index === 0 ? '<div class="photo-badge"><i class="bi bi-star-fill"></i> Главное</div>' : ''}
                <button type="button" class="photo-delete" data-index="${index}">
                    <i class="bi bi-x"></i>
                </button>
            `;

            item.addEventListener('dragstart', handleDragStart);
            item.addEventListener('dragover', handleDragOver);
            item.addEventListener('drop', handleDrop);
            item.addEventListener('dragend', handleDragEnd);

            photoGrid.appendChild(item);
        });

        document.querySelectorAll('.photo-delete').forEach(btn => {
            btn.addEventListener('click', function() {
                const index = parseInt(this.dataset.index);
                uploadedPhotos.splice(index, 1);
                renderPhotoGrid();
            });
        });
    }

    let draggedIndex = null;

    function handleDragStart(e) {
        draggedIndex = parseInt(this.dataset.index);
        this.style.opacity = '0.5';
    }

    function handleDragOver(e) {
        e.preventDefault();
        return false;
    }

    function handleDrop(e) {
        e.preventDefault();
        const dropIndex = parseInt(this.dataset.index);
        
        if (draggedIndex !== dropIndex) {
            const draggedItem = uploadedPhotos[draggedIndex];
            uploadedPhotos.splice(draggedIndex, 1);
            uploadedPhotos.splice(dropIndex, 0, draggedItem);
            renderPhotoGrid();
        }
        
        return false;
    }

    function handleDragEnd() {
        this.style.opacity = '1';
    }

    step2Back.addEventListener('click', () => goToStep(1));
    step2Next.addEventListener('click', () => {
        saveDraft();
        updatePreview();
        goToStep(3);
    });

    step3Back.addEventListener('click', () => goToStep(1));

    agreementCheck.addEventListener('change', function() {
        publishBtn.disabled = !this.checked;
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        if (!agreementCheck.checked) {
            alert('Необходимо согласиться с правилами размещения');
            return;
        }

        publishBtn.disabled = true;
        publishBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Публикация...';

        const formData = new FormData();
        formData.append('step', '3');
        formData.append('csrfmiddlewaretoken', document.querySelector('[name=csrfmiddlewaretoken]').value);

        try {
            const response = await fetch(window.location.href, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                localStorage.removeItem('listingDraft');
                window.location.href = data.redirect;
            } else {
                alert('Ошибка при публикации объявления');
                publishBtn.disabled = false;
                publishBtn.innerHTML = '<i class="bi bi-check-circle"></i> Опубликовать объявление';
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Произошла ошибка. Попробуйте еще раз.');
            publishBtn.disabled = false;
            publishBtn.innerHTML = '<i class="bi bi-check-circle"></i> Опубликовать объявление';
        }
    });

    function goToStep(step) {
        steps.forEach(s => s.classList.remove('active'));
        progressSteps.forEach(s => {
            s.classList.remove('active');
            s.classList.remove('completed');
        });

        document.querySelector(`.form-step[data-step="${step}"]`).classList.add('active');
        
        for (let i = 1; i <= totalSteps; i++) {
            const progressStep = document.querySelector(`.progress-step[data-step="${i}"]`);
            if (i < step) {
                progressStep.classList.add('completed');
            } else if (i === step) {
                progressStep.classList.add('active');
            }
        }

        currentStep = step;
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function validateStep1() {
        const errors = [];

        if (!categorySelect.value) errors.push('Выберите категорию');
        if (!titleInput.value.trim()) errors.push('Введите заголовок');
        if (!negotiableCheck.checked && !priceInput.value) errors.push('Укажите цену или отметьте "Договорная"');
        if (!citySelect.value) errors.push('Выберите город');
        if (!descriptionEditor.textContent.trim()) errors.push('Введите описание');

        if (errors.length > 0) {
            alert('Заполните обязательные поля:\n' + errors.join('\n'));
            return false;
        }

        return true;
    }

    function saveStep1Data() {
        formData = {
            category: categorySelect.value,
            categoryText: categorySelect.options[categorySelect.selectedIndex].text,
            title: titleInput.value,
            price: negotiableCheck.checked ? null : priceInput.value,
            isNegotiable: negotiableCheck.checked,
            city: citySelect.value,
            cityText: citySelect.options[citySelect.selectedIndex].text,
            address: addressInput.value,
            description: descriptionEditor.innerHTML
        };
    }

    function updatePreview() {
        document.getElementById('previewTitle').textContent = formData.title;
        
        if (formData.isNegotiable) {
            document.getElementById('previewPrice').textContent = 'Договорная';
        } else {
            document.getElementById('previewPrice').textContent = 
                new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' }).format(formData.price);
        }
        
        document.getElementById('previewLocation').innerHTML = 
            `<i class="bi bi-geo-alt"></i> ${formData.cityText}`;
        
        document.getElementById('previewDescription').innerHTML = formData.description;

        if (uploadedPhotos.length > 0) {
            document.getElementById('previewMainImage').src = uploadedPhotos[0].url;
        }

        document.getElementById('detailCategory').textContent = formData.categoryText;
        document.getElementById('detailPrice').textContent = formData.isNegotiable ? 
            'Договорная' : 
            new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' }).format(formData.price);
        document.getElementById('detailCity').textContent = formData.cityText;
        document.getElementById('detailPhotos').textContent = `${uploadedPhotos.length} шт.`;
    }

    function saveDraft() {
        const draft = {
            step: currentStep,
            formData: formData,
            photos: uploadedPhotos.map(p => p.url),
            timestamp: Date.now()
        };
        localStorage.setItem('listingDraft', JSON.stringify(draft));
    }

    function loadDraft() {
        const draft = localStorage.getItem('listingDraft');
        if (!draft) return;

        try {
            const data = JSON.parse(draft);
            
            if (Date.now() - data.timestamp > 24 * 60 * 60 * 1000) {
                localStorage.removeItem('listingDraft');
                return;
            }

            if (data.formData) {
                formData = data.formData;
                
                if (data.formData.category) categorySelect.value = data.formData.category;
                if (data.formData.title) titleInput.value = data.formData.title;
                if (data.formData.price) priceInput.value = data.formData.price;
                if (data.formData.isNegotiable) negotiableCheck.checked = true;
                if (data.formData.city) {
                    citySelect.value = data.formData.city;
                    cityAutocomplete.value = data.formData.cityText;
                }
                if (data.formData.address) addressInput.value = data.formData.address;
                if (data.formData.description) descriptionEditor.innerHTML = data.formData.description;
            }

            console.log('Черновик восстановлен');
        } catch (e) {
            console.error('Ошибка загрузки черновика:', e);
            localStorage.removeItem('listingDraft');
        }
    }

    setInterval(() => {
        if (currentStep === 1 && titleInput.value) {
            saveStep1Data();
            saveDraft();
        }
    }, 30000);
});
