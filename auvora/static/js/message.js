document.addEventListener("DOMContentLoaded", function() {
    const message = document.querySelectorAll('.message');
    message.forEach(message => {
        message.style.display = 'flex';
        setTimeout(() => {
            message.style.opacity = '1';
            message.style.transform = 'translateY(30px)';
            setTimeout(() => {
                message.style.opacity = '0';
                setTimeout(() => {
                    message.style.display = 'none';
                }, 500);
            }, 3000);
        }, 500);
    });
});