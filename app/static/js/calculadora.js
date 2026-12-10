/**
 * Lógica interactiva de la Calculadora 72h y conmutador de Alto Contraste (WCAG 2.1 AA).
 *
 * NOTA: Actualmente se aplican valores base uniformes (3.0 L/persona/día y 2000 kcal/persona/día).
 * En futuras iteraciones, las cantidades de agua y calorías para adultos, ancianos y niños
 * podrán variar según factores específicos de cada perfil.
 */
document.addEventListener("DOMContentLoaded", () => {
    const AGUA_LITROS_DIA = 3.0;
    const KCAL_ADULTO_DIA = 2000;
    const KCAL_NINO_DIA = 1600;
    const KCAL_ANCIANO_DIA = 1800;

    const PRECIO_ADULTO_DIA = 9.95;
    const PRECIO_NINO_DIA = 8.30;
    const PRECIO_ANCIANO_DIA = 9.30;

    const form = document.getElementById("form-calculadora");
    const resultadoBox = document.getElementById("resultado-calculadora");
    const resPersonas = document.getElementById("res-personas");
    const resAgua = document.getElementById("res-agua");
    const resCalorias = document.getElementById("res-calorias");
    const resKits = document.getElementById("res-kits");
    const resPrecio = document.getElementById("res-precio");

    if (form) {
        form.addEventListener("submit", (event) => {
            event.preventDefault();

            const adultos = Math.max(0, parseInt(document.getElementById("adultos").value, 10) || 0);
            const ninos = Math.max(0, parseInt(document.getElementById("ninos").value, 10) || 0);
            const ancianos = Math.max(0, parseInt(document.getElementById("ancianos").value, 10) || 0);
            const dias = Math.max(1, parseInt(document.getElementById("dias").value, 10) || 3);

            const totalPersonas = adultos + ninos + ancianos;
            const totalAgua = totalPersonas * AGUA_LITROS_DIA * dias;
            const totalCalorias = (
                adultos * KCAL_ADULTO_DIA +
                ninos * KCAL_NINO_DIA +
                ancianos * KCAL_ANCIANO_DIA
            ) * dias;

            const kitsAdulto = adultos * dias;
            const kitsNino = ninos * dias;
            const kitsAnciano = ancianos * dias;
            const precioEstimado =
                kitsAdulto * PRECIO_ADULTO_DIA +
                kitsNino * PRECIO_NINO_DIA +
                kitsAnciano * PRECIO_ANCIANO_DIA;

            const modulos = [];
            if (kitsAdulto > 0) modulos.push(`${kitsAdulto} Adulto`);
            if (kitsNino > 0) modulos.push(`${kitsNino} Niño`);
            if (kitsAnciano > 0) modulos.push(`${kitsAnciano} Anciano`);

            resPersonas.textContent = totalPersonas.toString();
            resAgua.textContent = totalAgua.toFixed(1);
            resCalorias.textContent = totalCalorias.toLocaleString("es-ES");
            resKits.textContent = modulos.length > 0 ? modulos.join(" · ") : "Ninguno";
            resPrecio.textContent = precioEstimado.toFixed(2).replace(".", ",");

            const cartAdultos = document.getElementById("cart-adultos");
            const cartNinos = document.getElementById("cart-ninos");
            const cartAncianos = document.getElementById("cart-ancianos");
            const cartDias = document.getElementById("cart-dias");
            if (cartAdultos) cartAdultos.value = adultos;
            if (cartNinos) cartNinos.value = ninos;
            if (cartAncianos) cartAncianos.value = ancianos;
            if (cartDias) cartDias.value = dias;

            resultadoBox.hidden = false;
        });
    }

    // Conmutador de modo Alto Contraste nocturno (WCAG 2.1 AA)
    const btnContraste = document.getElementById("btn-alto-contraste");
    const STORAGE_KEY = "resceu_high_contrast";

    const aplicarContraste = (activo) => {
        document.body.classList.toggle("high-contrast", activo);
        if (btnContraste) {
            btnContraste.setAttribute("aria-pressed", String(activo));
        }
    };

    const preferenciaGuardada = localStorage.getItem(STORAGE_KEY) === "true";
    aplicarContraste(preferenciaGuardada);

    if (btnContraste) {
        btnContraste.addEventListener("click", () => {
            const nuevoEstado = !document.body.classList.contains("high-contrast");
            aplicarContraste(nuevoEstado);
            localStorage.setItem(STORAGE_KEY, String(nuevoEstado));
        });
    }
});
