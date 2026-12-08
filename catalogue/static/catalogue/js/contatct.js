// Opens the confirmation modal when the page has just been reloaded after a successful submission.
// The modal only exists in the page when Django rendered it (the "sent" details were in the session).
const confirmModalElement = document.querySelector("#confirm-modal");

if (confirmModalElement !== null) {
    const confirmModal = new bootstrap.Modal(confirmModalElement);
    confirmModal.show();
}