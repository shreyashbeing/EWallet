document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (toggle && sidebar) toggle.addEventListener("click", () => sidebar.classList.toggle("open"));
  document.querySelectorAll("[data-modal]").forEach(btn => btn.addEventListener("click", () => {
    const modal = document.getElementById(btn.dataset.modal);
    if (modal) modal.classList.add("show");
  }));
  document.querySelectorAll("[data-close]").forEach(btn => btn.addEventListener("click", () => btn.closest(".modal-backdrop").classList.remove("show")));
  document.querySelectorAll(".modal-backdrop").forEach(modal => modal.addEventListener("click", e => {
    if (e.target === modal) modal.classList.remove("show");
  }));
  document.querySelectorAll("[data-amount]").forEach(btn => btn.addEventListener("click", () => {
    const input = btn.closest("form").querySelector('input[name="amount"]');
    if (input) input.value = btn.dataset.amount;
  }));
});
