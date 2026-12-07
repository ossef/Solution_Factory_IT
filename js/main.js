const counter = document.getElementById("counter");
let count = 0;
counter.addEventListener("click", () => {
  count++;
  counter.textContent = `Clics : ${count}`;
});

document
  .getElementById("theme-toggle")
  .addEventListener("click", () => document.body.classList.toggle("dark"));
