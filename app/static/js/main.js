document.addEventListener("DOMContentLoaded", () => {
  // 1. Controle do Banner de Transparência LGPD
  const lgpdBanner = document.getElementById("lgpd-banner");
  const acceptLgpdBtn = document.getElementById("accept-lgpd-btn");

  if (lgpdBanner && !localStorage.getItem("vitrine_local_lgpd_ack")) {
    lgpdBanner.style.display = "flex";
  }

  if (acceptLgpdBtn && lgpdBanner) {
    acceptLgpdBtn.addEventListener("click", () => {
      localStorage.setItem("vitrine_local_lgpd_ack", "true");
      lgpdBanner.style.display = "none";
    });
  }

  // 2. Adição rápida ao carrinho sem recarregar a página (AJAX/Fetch)
  const ajaxCartForms = document.querySelectorAll(".ajax-add-cart");
  const cartCounter = document.getElementById("navbar-cart-count");

  ajaxCartForms.forEach((form) => {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const formData = new FormData(form);
      const submitBtn = form.querySelector("button[type='submit']");
      const originalText = submitBtn ? submitBtn.textContent : "";

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Adicionando...";
      }

      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: formData,
          headers: { "X-Requested-With": "XMLHttpRequest" },
        });
        const data = await response.json();
        if (data.status === "success" && cartCounter) {
          cartCounter.textContent = data.cart_count;
          if (submitBtn) submitBtn.textContent = "Adicionado!";
        }
      } catch (err) {
        form.submit();
      } finally {
        setTimeout(() => {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
          }
        }, 900);
      }
    });
  });
});