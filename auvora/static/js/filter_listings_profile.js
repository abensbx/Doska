const listingsFales = Array.from(document.querySelectorAll('#False'));
const listingsTrue = Array.from(document.querySelectorAll('#True'));
const arrayButton = Array.from(document.querySelectorAll('#filterButton'));

function filterListings(button) {
    arrayButton.forEach(function (b) {
        b.className = '';
    });
    button.className = 'active';

    displayForFalse = 'block';
    displayForTrue = 'block';

    if (button.value == 'active') {
        displayForFalse = 'none';
    } else if (button.value == 'verification') {
        displayForTrue = 'none';
    };

    listingsFales.forEach(function (fb) {
        fb.style.display = displayForFalse;
    });

    listingsTrue.forEach(function (tb) {
        tb.style.display = displayForTrue;
    });
};