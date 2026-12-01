(() => {
    const viewport = document.querySelector('.promotion-viewport');
    const track = viewport?.querySelector('.promotion-track');
    const groups = track ? Array.from(track.querySelectorAll('.promotion-group')) : [];
    if (!viewport || !track || groups.length < 2 || !groups[0].children.length) return;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const previous = document.querySelector('.promotion-prev');
    const next = document.querySelector('.promotion-next');
    let offset = 0;
    let frame;
    let lastTime = 0;
    let paused = false;
    let dragging = false;
    let pointerStart = 0;
    let offsetStart = 0;
    let groupWidth = 0;

    function renderizar() {
        track.style.transform = `translate3d(${-offset}px, 0, 0)`;
    }

    function atualizarLargura() {
        groupWidth = groups[0].getBoundingClientRect().width;
        offset %= groupWidth || 1;
        renderizar();
    }

    function animar(tempo) {
        if (!paused && !document.hidden && !reducedMotion.matches && groupWidth) {
            if (lastTime) offset = (offset + ((tempo - lastTime) * 0.035)) % groupWidth;
            renderizar();
        }
        lastTime = tempo;
        frame = window.requestAnimationFrame(animar);
    }

    function pausar() {
        paused = true;
        lastTime = 0;
    }

    function retomar() {
        paused = false;
        lastTime = 0;
    }

    function avancar(direcao) {
        if (!groupWidth) return;
        offset = (offset + direcao * viewport.clientWidth * 0.8 + groupWidth) % groupWidth;
        renderizar();
    }

    viewport.addEventListener('pointerenter', pausar);
    viewport.addEventListener('pointerleave', () => {
        if (!dragging) retomar();
    });
    viewport.addEventListener('pointerdown', event => {
        dragging = true;
        pausar();
        pointerStart = event.clientX;
        offsetStart = offset;
        viewport.classList.add('is-dragging');
        viewport.setPointerCapture(event.pointerId);
    });
    viewport.addEventListener('pointermove', event => {
        if (!dragging || !groupWidth) return;
        const distancia = pointerStart - event.clientX;
        if (Math.abs(distancia) > 5) event.preventDefault();
        offset = ((offsetStart + distancia) % groupWidth + groupWidth) % groupWidth;
        renderizar();
    });

    const finalizarArraste = () => {
        if (!dragging) return;
        dragging = false;
        viewport.classList.remove('is-dragging');
        if (window.matchMedia('(hover: hover)').matches && viewport.matches(':hover')) pausar();
        else retomar();
    };

    viewport.addEventListener('pointerup', finalizarArraste);
    viewport.addEventListener('pointercancel', finalizarArraste);
    previous?.addEventListener('click', () => avancar(-1));
    next?.addEventListener('click', () => avancar(1));
    document.addEventListener('visibilitychange', () => {
        lastTime = 0;
    });
    reducedMotion.addEventListener('change', () => {
        lastTime = 0;
    });
    window.addEventListener('resize', atualizarLargura);
    groups[0].querySelectorAll('img').forEach(image => {
        if (!image.complete) image.addEventListener('load', atualizarLargura, { once: true });
    });

    atualizarLargura();
    frame = window.requestAnimationFrame(animar);
    window.addEventListener('pagehide', () => window.cancelAnimationFrame(frame), { once: true });
})();
