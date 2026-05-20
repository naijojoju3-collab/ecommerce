function csrfToken(form) {
  return form.querySelector("[name=csrfmiddlewaretoken]").value;
}

function showCartToast(message) {
  const element = document.getElementById("cart-toast");
  if (!element || !window.bootstrap) return;
  const body = element.querySelector(".toast-body");
  if (body) body.textContent = message;
  window.bootstrap.Toast.getOrCreateInstance(element).show();
}

async function submitAjaxCart(form) {
  const response = await fetch(form.action, {
    method: "POST",
    headers: {
      "X-Requested-With": "XMLHttpRequest",
      "X-CSRFToken": csrfToken(form),
    },
    body: new FormData(form),
  });
  const data = await response.json();
  if (data.ok) {
    const count = document.getElementById("cart-count");
    if (count) count.textContent = data.count;
    showCartToast("Cart updated.");
  }
}

document.querySelectorAll(".ajax-cart, .ajax-cart-update").forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    submitAjaxCart(form);
  });
});
