// Minimal client-side behaviour — no framework needed for a 7-page dashboard.

document.addEventListener("DOMContentLoaded", () => {
  // Auto-scroll log console to bottom on load
  const console_ = document.querySelector(".console");
  if (console_) {
    console_.scrollTop = console_.scrollHeight;
  }

  // Animate bar chart entrance (grows from 0 to its rendered height)
  document.querySelectorAll(".bar[data-height]").forEach((bar, i) => {
    const target = bar.getAttribute("data-height");
    bar.style.height = "0px";
    requestAnimationFrame(() => {
      setTimeout(() => {
        bar.style.transition = "height 0.6s ease";
        bar.style.height = target;
      }, 60 + i * 40);
    });
  });

  // Animate severity distribution bars
  document.querySelectorAll(".sev-bar-fill[data-width]").forEach((bar, i) => {
    const target = bar.getAttribute("data-width");
    bar.style.width = "0%";
    setTimeout(() => {
      bar.style.transition = "width 0.6s ease";
      bar.style.width = target;
    }, 60 + i * 60);
  });
});
