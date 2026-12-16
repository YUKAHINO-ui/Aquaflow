// Small client-side helper: confirm before submitting forms marked with data-confirm.
document.addEventListener("submit", function (event) {
  const message = event.target.dataset.confirm;
  if (message && !window.confirm(message)) event.preventDefault();
});
