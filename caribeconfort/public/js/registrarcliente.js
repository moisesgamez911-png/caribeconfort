(function () {

    document.querySelectorAll(".rg-toggle").forEach((btn) => {
        btn.addEventListener("click", () => {
            const input = document.getElementById(btn.dataset.toggle);
            if (!input) return;

            const mostrar = input.type === "password";
            input.type = mostrar ? "text" : "password";
            btn.classList.toggle("activo", mostrar);
        });
    });


    const form = document.querySelector(".registro-form");

    document.querySelectorAll('input[inputmode="numeric"]').forEach((input) => {
        input.addEventListener('input', () => {
            input.value = input.value.replace(/[^0-9]/g, '');
        });
    });

    if (form) {
        form.addEventListener("submit", (e) => {
            const nombre     = form.querySelector("[name='nombre']").value.trim();
            const apellido   = form.querySelector("[name='apellido']").value.trim();
            const correo     = form.querySelector("[name='correo']").value.trim();
            const telefono   = form.querySelector("[name='telefono']").value.trim();
            const tipoDoc    = form.querySelector("[name='tipo_documento']").value;
            const numDoc     = form.querySelector("[name='numero_documento']").value.trim();
            const nacionalid = form.querySelector("[name='nacionalidad']").value;
            const pass1      = form.querySelector("[name='password']").value;
            const pass2      = form.querySelector("[name='password2']").value;

            const errores = [];
            const nombreValido = (valor) => {
                const normalizado = valor.normalize("NFC").trim().replace(/\s+/gu, " ");
                if (!/^[\p{L}\p{M}]+(?:[ '\u2019\u02bc\-\u2010\u2011\u00b7][\p{L}\p{M}]+)*$/u.test(normalizado)) return false;
                const letras = Array.from(normalizado.matchAll(/[\p{L}]/gu), (coincidencia) => coincidencia[0].toLocaleLowerCase());
                if (letras.length < 2 || /(.)\1{3,}/u.test(letras.join(""))) return false;
                if (letras.length >= 10) {
                    const frecuencias = new Map();
                    letras.forEach((letra) => frecuencias.set(letra, (frecuencias.get(letra) || 0) + 1));
                    if (Math.max(...frecuencias.values()) / letras.length > 0.7) return false;
                }
                return true;
            };

            if (!nombre) errores.push("El nombre es obligatorio.");
            else if (!nombreValido(nombre)) errores.push("Escribe un nombre válido usando letras, espacios, apóstrofos o guiones.");
            if (!apellido) errores.push("El apellido es obligatorio.");
            else if (!nombreValido(apellido)) errores.push("Escribe un apellido válido usando letras, espacios, apóstrofos o guiones.");
            if (!correo)     errores.push("El correo es obligatorio.");
            if (!telefono)   errores.push("El teléfono es obligatorio.");
            if (!tipoDoc)    errores.push("Selecciona el tipo de documento.");
            if (!numDoc)     errores.push("El número de documento es obligatorio.");
            if (!nacionalid) errores.push("Selecciona tu nacionalidad.");
            if (pass1.length < 6) errores.push("La contraseña debe tener al menos 6 caracteres.");
            if (pass1 !== pass2)  errores.push("Las contraseñas no coinciden.");

            if (errores.length) {
                e.preventDefault();
                window.ccAlert("Por favor corrige:\n\n• " + errores.join("\n• "));
                return;
            }

            const btn = form.querySelector(".rg-submit");
            if (btn) {
                btn.disabled = true;
                btn.innerHTML = "Creando cuenta...";
            }
        });
    }


})();

(function () {

    const modal  = document.getElementById("modalCodigo");
    const btnX   = document.getElementById("cerrarModalCodigo");

    if (!modal) return;

    function cerrarModal() {
        modal.style.display = "none";
    }

    function abrirModal() {
        modal.style.display = "flex";
        const input = modal.querySelector(".modal-codigo-input");
        if (input) setTimeout(() => input.focus(), 100);
    }

    if (btnX) btnX.addEventListener("click", cerrarModal);

    modal.addEventListener("click", (e) => {
        if (e.target === modal) cerrarModal();
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal.style.display === "flex") {
            cerrarModal();
        }
    });

    if (modal.style.display === "flex") {
        const input = modal.querySelector(".modal-codigo-input");
        if (input) setTimeout(() => input.focus(), 150);
    }

})();
