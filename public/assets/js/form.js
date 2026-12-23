// La direccion de ventas no va escrita entera en ningun archivo del sitio: los
// robots que recolectan correos leen el HTML y el codigo tal cual. Se arma aqui,
// al abrir la pagina (Ricardo, 23-12-2026, por el spam que llega a ventas).
function correoVentas() {
  return ["sales", "andesharvest.com"].join(String.fromCharCode(64));
}
document.querySelectorAll("a.eml").forEach(function (a) {
  var c = [a.getAttribute("data-u"), a.getAttribute("data-d")].join(String.fromCharCode(64));
  a.textContent = c;
  a.setAttribute("href", "mailto:" + c);
});

// Formulario de contacto estático: abre el cliente de correo con los datos
// y muestra el mensaje de confirmación (igual que el aviso del sitio original).
document.querySelectorAll("form.contact-form").forEach(function (f) {
  f.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(f);
    var subject = d.get("subject") || "Andes Harvest — contacto web";
    var body = (d.get("name") || "") + " <" + (d.get("email") || "") + ">\n\n" + (d.get("message") || "");
    window.location.href =
      "mailto:" + correoVentas() + "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(body);
    var note = f.querySelector(".form-note");
    if (note) note.classList.add("show");
  });
});
