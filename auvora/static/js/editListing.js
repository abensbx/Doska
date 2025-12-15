const modalApprove = document.getElementById('modalApproveListing');
const modalDelete = document.getElementById('modalDeleteListing');

function openModalApprove() {
    modalApprove.style.display = 'flex';
    modalApprove.style.animation = 'backDropOpenListing 0.2s forwards';
    document.body.style.overflow = 'hidden';
};

function closeModalApprove() {
    modalApprove.style.animation = 'backDropCloseListing 0.2s forwards';
    document.body.style.overflow = 'auto';
};

function openModalDelete() {
    modalDelete.style.display = 'flex';
    modalDelete.style.animation = 'backDropOpenListing 0.2s forwards';
    document.body.style.overflow = 'hidden';
};

function closeModalDelete() {
    modalDelete.style.animation = 'backDropCloseListing 0.2s forwards';
    document.body.style.overflow = 'auto';
};