"use strict";

const cuerpo = document.body;
const abrirMenu = document.querySelector("#abrir-menu");
const barraLateral = document.querySelector("#barra-lateral");
const zonaPrincipal = document.querySelector(".app-main");
const cerrarMenu = barraLateral.querySelector("[data-cerrar-menu]");
const pantallaMovil = window.matchMedia("(max-width: 900px)");

cuerpo.classList.add("js");

function mostrarMenu(abierto) {
  cuerpo.classList.toggle("menu-open", abierto);
  abrirMenu.setAttribute("aria-expanded", String(abierto));
  zonaPrincipal.inert = abierto;
  if (abierto) {
    cerrarMenu.focus();
  } else if (pantallaMovil.matches) {
    abrirMenu.focus();
  }
}

abrirMenu.addEventListener("click", () => mostrarMenu(true));
document.querySelectorAll("[data-cerrar-menu]").forEach((boton) => {
  boton.addEventListener("click", () => mostrarMenu(false));
});
pantallaMovil.addEventListener("change", (evento) => {
  if (!evento.matches && cuerpo.classList.contains("menu-open")) {
    mostrarMenu(false);
  }
});
document.addEventListener("keydown", (evento) => {
  if (!cuerpo.classList.contains("menu-open")) return;
  if (evento.key === "Escape") {
    mostrarMenu(false);
  }
  if (evento.key === "Tab") {
    const enlaces = barraLateral.querySelectorAll("a, button");
    const primero = enlaces[0];
    const ultimo = enlaces[enlaces.length - 1];
    if (evento.shiftKey && document.activeElement === primero) {
      evento.preventDefault();
      ultimo.focus();
    } else if (!evento.shiftKey && document.activeElement === ultimo) {
      evento.preventDefault();
      primero.focus();
    }
  }
});

document.addEventListener("submit", (evento) => {
  const mensaje = evento.target.dataset.confirmar;
  if (mensaje && !window.confirm(mensaje)) {
    evento.preventDefault();
  }
});
