document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('globalSearch');
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                const query = this.value.trim();
                if (query) {
                    window.location.href = '/admin/listings/?q=' + encodeURIComponent(query);
                }
            }
        });
    }

    const tableSearch = document.getElementById('searchInput');
    if (tableSearch) {
        tableSearch.addEventListener('input', function() {
            const query = this.value.toLowerCase();
            const rows = document.querySelectorAll('.data-table tbody tr');
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(query) ? '' : 'none';
            });
        });
    }

    const citySearch = document.getElementById('searchCity');
    if (citySearch) {
        citySearch.addEventListener('input', function() {
            const query = this.value.toLowerCase();
            const rows = document.querySelectorAll('.data-table tbody tr');
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(query) ? '' : 'none';
            });
        });
    }

    document.querySelectorAll('.btn-danger[data-confirm]').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const message = this.dataset.confirm || 'Вы уверены?';
            const form = this.closest('form');
            
            if (typeof showModal === 'function') {
                showModal({
                    title: 'Подтверждение',
                    text: message,
                    type: 'danger',
                    confirmText: 'Да',
                    onConfirm: () => {
                        if (form) {
                            form.submit();
                        } else {
                            // Если нет формы, кликаем по кнопке напрямую
                            this.removeAttribute('data-confirm');
                            this.click();
                        }
                    }
                });
            }
        });
    });
});
