document.addEventListener("DOMContentLoaded", () => {
  const cartForm = document.getElementById("cart-form");
  if (!cartForm) return;

  cartForm.addEventListener("submit", (e) => {
    document.querySelectorAll(".dynamic-item").forEach((el) => el.remove());

    const qtyInputs = document.querySelectorAll(".qty-input");
    let hasItems = false;

    qtyInputs.forEach((input) => {
      const qty = parseInt(input.value || "0", 10);
      if (qty > 0) {
        hasItems = true;
        const id = input.dataset.itemId;

        const hiddenId = document.createElement("input");
        hiddenId.type = "hidden";
        hiddenId.name = "item_id";
        hiddenId.value = id;
        hiddenId.classList.add("dynamic-item");
        cartForm.appendChild(hiddenId);

        const hiddenQty = document.createElement("input");
        hiddenQty.type = "hidden";
        hiddenQty.name = "quantity";
        hiddenQty.value = qty;
        hiddenQty.classList.add("dynamic-item");
        cartForm.appendChild(hiddenQty);
      }
    });

    if (!hasItems) {
      e.preventDefault();
      alert("Please select at least one service with quantity > 0.");
    }
  });
});
