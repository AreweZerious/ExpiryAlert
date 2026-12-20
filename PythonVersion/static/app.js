document.addEventListener("DOMContentLoaded", () => {
  const search = document.getElementById("topSearch");
  if (search) {
    const params = new URLSearchParams(window.location.search);
    search.value = params.get("q") || "";
    search.addEventListener("keydown", event => {
      if (event.key === "Enter") {
        event.preventDefault();
        const q = search.value.trim();
        window.location.href = "/inventory" + (q ? "?q=" + encodeURIComponent(q) : "");
      }
    });
  }
  const flashes = document.querySelectorAll(".flash");
  flashes.forEach(item => setTimeout(() => {
    item.style.opacity = "0";
    item.style.transform = "translateY(-5px)";
    setTimeout(() => item.remove(), 350);
  }, 4500));
});
