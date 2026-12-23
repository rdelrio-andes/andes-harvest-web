// La direccion de ventas no va escrita entera en ningun archivo del sitio: los
// robots que recolectan correos leen el HTML y el codigo tal cual. Se arma aqui,
// al abrir la pagina (Ricardo, 23-12-2026, por el spam que llega a ventas).
function correoVentas() {
  return ["sales", "andesharvest.com"].join(String.fromCharCode(64));
}
document.querySelectorAll("a.eml").forEach(function (a) {
  var c = [a.getAttribute("data-u"), a.getAttribute("data-d")].join(String.fromCharCode(64));
  a.textContent = c;   // el enlace lleva al formulario de contacto, no abre el correo (Ricardo, 23-12-2026)
});

// Formulario de contacto: el mensaje se envia al CMS (cms.andesharvest.com), que
// lo reenvia a ventas con el «Responder» apuntando al visitante (Ricardo,
// 23-12-2026). Antes solo abria el programa de correo del visitante y, si no
// tenia uno, el boton no hacia nada.
//
// El captcha lo decide el CMS: Turnstile de Cloudflare si tiene sus claves, o
// una pregunta simple si no. Se pide recien cuando la persona empieza a escribir,
// para no golpear al CMS con cada visita. Si el CMS no responde, el formulario
// vuelve a abrir el programa de correo, como antes: nunca se pierde la consulta.
(function () {
  var ES = document.documentElement.lang === "es";
  var T = ES ? {
    enviando: "Enviando…", ok: "¡Gracias! Mensaje enviado. Te responderemos pronto.",
    captcha: "Responde la verificación para enviar.", malo: "Respuesta incorrecta. Prueba con la nueva pregunta.", faltan: "Completa nombre, correo y mensaje.",
    muchos: "Demasiados mensajes seguidos. Intenta en una hora.", pregunta: "Verificación:"
  } : {
    enviando: "Sending…", ok: "Thank you! Your message was sent. We will reply soon.",
    captcha: "Please complete the verification to send.", malo: "Wrong answer. Please try the new question.", faltan: "Please fill in name, email and message.",
    muchos: "Too many messages. Please try again in an hour.", pregunta: "Verification:"
  };

  function porCorreo(f) {
    var d = new FormData(f);
    var subject = d.get("subject") || "Andes Harvest — contacto web";
    var body = (d.get("name") || "") + " <" + (d.get("email") || "") + ">\n\n" + (d.get("message") || "");
    window.location.href = "mailto:" + correoVentas() + "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(body);
  }

  var turnstileListo = null;
  function cargarTurnstile() {
    if (!turnstileListo) {
      turnstileListo = new Promise(function (ok, mal) {
        var sc = document.createElement("script");
        sc.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
        sc.async = true; sc.onload = function () { ok(); }; sc.onerror = mal;
        document.head.appendChild(sc);
      });
    }
    return turnstileListo;
  }

  document.querySelectorAll("form.contact-form").forEach(function (f) {
    var api = f.getAttribute("data-api");
    var note = f.querySelector(".form-note");
    var boton = f.querySelector("button[type=submit]");
    var estado = { modo: null, token: null, widget: null, cargando: null };

    // Campo trampa: invisible para las personas, los robots lo llenan.
    var trampa = document.createElement("input");
    trampa.type = "text"; trampa.name = "website"; trampa.tabIndex = -1; trampa.autocomplete = "off";
    trampa.setAttribute("aria-hidden", "true"); trampa.className = "hp";
    f.appendChild(trampa);

    var caja = document.createElement("div");
    caja.className = "captcha-box";
    f.insertBefore(caja, f.querySelector(".send-row"));

    function aviso(txt, bien) {
      if (!note) return;
      note.textContent = txt;
      note.classList.toggle("error", !bien);
      note.classList.add("show");
    }

    function prepararCaptcha() {
      if (!api) return Promise.reject();
      if (estado.cargando) return estado.cargando;
      estado.cargando = fetch(api + "?lang=" + (ES ? "es" : "en"), { cache: "no-store" })
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (j) {
          estado.modo = j.modo;
          caja.innerHTML = "";
          if (j.modo === "turnstile") {
            caja.classList.add("cf");   // la casilla de Cloudflare va centrada en el formulario
            return cargarTurnstile().then(function () {
              estado.widget = window.turnstile.render(caja, {
                sitekey: j.siteKey, language: ES ? "es" : "en",
                callback: function (t) { estado.token = t; },
                "expired-callback": function () { estado.token = null; }
              });
            });
          }
          estado.token = j.token;
          var lab = document.createElement("label");
          lab.className = "captcha-q";
          lab.textContent = T.pregunta + " " + j.pregunta;
          var inp = document.createElement("input");
          inp.type = "text"; inp.name = "captcha_respuesta"; inp.inputMode = "numeric"; inp.required = true;
          inp.placeholder = ES ? "Respuesta (en números)" : "Answer (in digits)";
          caja.appendChild(lab); caja.appendChild(inp);
        })
        .catch(function () { estado.modo = "correo"; });
      return estado.cargando;
    }

    f.addEventListener("focusin", function () { prepararCaptcha(); }, { once: true });

    f.addEventListener("submit", function (e) {
      e.preventDefault();
      prepararCaptcha().then(function () {
        if (estado.modo === "correo" || !estado.modo) { porCorreo(f); aviso(T.ok, true); return; }
        var d = new FormData(f);
        var datos = {
          name: d.get("name") || "", email: d.get("email") || "", subject: d.get("subject") || "",
          message: d.get("message") || "", website: d.get("website") || "", lang: ES ? "es" : "en"
        };
        if (estado.modo === "turnstile") {
          if (!estado.token) { aviso(T.captcha, false); return; }
          datos.cf_token = estado.token;
        } else {
          datos.captcha_token = estado.token;
          datos.captcha_respuesta = d.get("captcha_respuesta") || "";
        }
        boton.disabled = true; aviso(T.enviando, true);
        fetch(api, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(datos) })
          .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { r: r, j: j }; }); })
          .then(function (x) {
            boton.disabled = false;
            if (x.r.ok && x.j.ok) {
              f.reset(); aviso(T.ok, true);
              if (estado.widget !== null && window.turnstile) { window.turnstile.reset(estado.widget); estado.token = null; }
              else { estado.cargando = null; prepararCaptcha(); }
              return;
            }
            var err = x.j.error;
            if (err === "captcha") {
              aviso(estado.modo === "propio" ? T.malo : T.captcha, false);
              if (estado.widget !== null && window.turnstile) { window.turnstile.reset(estado.widget); estado.token = null; }
              else { estado.cargando = null; prepararCaptcha(); }
            } else if (err === "incomplete") aviso(T.faltan, false);
            else if (err === "too_many") aviso(T.muchos, false);
            else { porCorreo(f); aviso(T.ok, true); }   // el CMS no pudo: que no se pierda la consulta
          })
          .catch(function () { boton.disabled = false; porCorreo(f); aviso(T.ok, true); });
      });
    });
  });
})();
