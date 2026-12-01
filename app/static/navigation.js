const navigationHeader = document.querySelector('.main-header');
const navigationMenu = document.getElementById('main-navigation');
const navigationToggle = document.querySelector('.nav-menu-toggle');

function fecharMenuNavegacao(devolverFoco = false) {
    if (!navigationMenu || !navigationToggle) return;
    navigationMenu.classList.remove('is-open');
    navigationToggle.setAttribute('aria-expanded', 'false');
    navigationMenu.querySelectorAll('.nav-dropdown[open]').forEach(dropdown => {
        dropdown.open = false;
    });
    if (devolverFoco) navigationToggle.focus();
}

navigationToggle?.addEventListener('click', () => {
    const aberto = navigationMenu.classList.toggle('is-open');
    navigationToggle.setAttribute('aria-expanded', String(aberto));
    if (!aberto) {
        navigationMenu.querySelectorAll('.nav-dropdown[open]').forEach(dropdown => {
            dropdown.open = false;
        });
    }
});

navigationMenu?.addEventListener('click', evento => {
    if (evento.target.closest('a')) fecharMenuNavegacao();
});

navigationHeader?.addEventListener('click', evento => {
    if (evento.target.closest('.nav-dropdown')) return;
    navigationMenu?.querySelectorAll('.nav-dropdown[open]').forEach(dropdown => {
        dropdown.open = false;
    });
});

document.addEventListener('click', evento => {
    if (navigationHeader && !navigationHeader.contains(evento.target)) fecharMenuNavegacao();
});

navigationHeader?.addEventListener('focusout', evento => {
    if (evento.relatedTarget && navigationHeader.contains(evento.relatedTarget)) return;
    navigationMenu?.querySelectorAll('.nav-dropdown[open]').forEach(dropdown => {
        dropdown.open = false;
    });
    if (window.matchMedia('(max-width: 900px)').matches) fecharMenuNavegacao();
});

document.addEventListener('keydown', evento => {
    if (evento.key !== 'Escape') return;
    const dropdownAberto = navigationMenu?.querySelector('.nav-dropdown[open]');
    if (dropdownAberto) {
        dropdownAberto.open = false;
        dropdownAberto.querySelector('summary')?.focus();
        return;
    }
    fecharMenuNavegacao(true);
});
