const arrayCodeVerify = Array.from(document.querySelectorAll('.code-input'));
const containerInput = document.querySelector('.code-input-container');
const submitCode = document.querySelector('.form-verify-code');

arrayCodeVerify[0].focus();

arrayCodeVerify[5].addEventListener('input', function() {
    if (this.value.length == 1) {
        submitCode.submit();
    }
});

containerInput.addEventListener('paste', function(event) {
    event.preventDefault();
    const pasteData = event.clipboardData.getData('text').trim();

    if (/^\d{6}$/.test(pasteData)) {
        for (let i = 0; i < 6; i++) {
            arrayCodeVerify[i].value = pasteData[i];
        }
        arrayCodeVerify[5].focus();
        submitCode.submit();
    }
});

arrayCodeVerify.forEach(function(input, index) {
    input.addEventListener('input', function(event) {
        if (this.value.length >= 1){
            this.value = this.value.charAt(0);
            if (arrayCodeVerify[index + 1]){
                arrayCodeVerify[index + 1].focus();
            };
        };
    });
    input.addEventListener('keydown', function(event) {
        if (event.key == 'Backspace' && this.value.length == 0) {
            if (arrayCodeVerify[index - 1]){
                arrayCodeVerify[index - 1].focus();
            };
        } else if (event.key == 'ArrowLeft'){
            if (arrayCodeVerify[index - 1]){
                arrayCodeVerify[index - 1].focus();
            };
        } else if (event.key == 'ArrowRight'){
            if (arrayCodeVerify[index + 1]){
                arrayCodeVerify[index + 1].focus();
            };
        };
    });
});