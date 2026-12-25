(function () {
    'use strict';
    var root = new URL('../', document.currentScript.src);
    var german = document.documentElement.lang === 'de';
    var still = matchMedia('(prefers-reduced-motion: reduce)');

    /* Waveform: two bundles of fine strands, slightly out of phase.
       After the Waveform component of EVA-UI (ff.bio/ui/evangelion, MIT). */
    var canvas = document.querySelector('.wave');
    if (canvas) {
        var ctx = canvas.getContext('2d'), colours = [];
        var phase = 0.5, target = 0.5, visible = true, frame = 0, w = 0, h = 0;

        function readColours() {
            colours = getComputedStyle(document.documentElement).getPropertyValue('--wave').split(',').map(function (c) { return c.trim(); });
            start();
        }
        function bundle(colour, shift, time) {
            ctx.strokeStyle = colour;
            for (var i = 0; i < 14; i++) {
                var lag = i * 0.055;
                ctx.beginPath();
                for (var x = -4; x <= w + 4; x += 4) {
                    var u = x / Math.max(45, Math.min(w / 9, 150));
                    var swell = 0.6 + 0.4 * Math.sin(u * 0.36 + time * 0.4 + i * 0.05);
                    ctx.lineTo(x, h / 2 + h * 0.42 * swell * Math.sin(u + time + shift + lag));
                }
                ctx.stroke();
            }
        }
        function draw(ms) {
            var time = ms / 4000;
            phase += (target - phase) * 0.04;
            ctx.clearRect(0, 0, w, h);
            ctx.lineWidth = 0.6;
            colours.forEach(function (colour, n) {
                ctx.globalAlpha = n ? 0.55 : 0.3;
                bundle(colour, phase * n, time);
            });
        }
        function loop(ms) {
            draw(ms);
            frame = visible && !still.matches ? requestAnimationFrame(loop) : 0;
        }
        function start() { if (!frame) { frame = requestAnimationFrame(loop); } }
        readColours();
        addEventListener('themechange', readColours);
        new ResizeObserver(function () {
            var ratio = window.devicePixelRatio || 1;
            w = canvas.clientWidth; h = canvas.clientHeight;
            canvas.width = w * ratio; canvas.height = h * ratio;
            ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
            start();
        }).observe(canvas);
        new IntersectionObserver(function (e) { visible = e[0].isIntersecting; if (visible) { start(); } }).observe(canvas);
        still.addEventListener('change', start);
        addEventListener('pointermove', function (e) { target = (e.clientX / innerWidth) * 1.6 - 0.3; }, { passive: true });
    }

    /* On narrow screens the timeline scrolls; start at the present. */
    var graph = document.querySelector('.graph');
    if (graph) { graph.scrollLeft = graph.scrollWidth; }

    /* Console: opened from the navigation, the footer cursor or with the key left of 1. */
    var cursor = document.querySelector('.cursor');
    if (!cursor || !window.HTMLDialogElement) { return; }
    var home = new URL(german ? 'de/' : './', root);
    var sections = ['work', 'teaching', 'research', 'security', 'personal', 'music'];
    var other = document.querySelector('.lang');
    var names = ['help', 'ls', 'cat', 'open', 'lang', 'eva', 'cow', 'clear', 'exit'].filter(function (n) { return other || n !== 'lang'; });
    var past = [], at = 0;

    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'cursor';
    button.textContent = cursor.textContent;
    button.setAttribute('aria-haspopup', 'dialog');
    cursor.replaceWith(button);

    var prompt = document.createElement('button');
    prompt.type = 'button';
    prompt.className = 'prompt';
    prompt.innerHTML = '&gt;_<span> ' + (german ? 'konsole' : 'console') + '</span>';
    prompt.setAttribute('aria-label', german ? 'Konsole' : 'Console');
    prompt.setAttribute('aria-haspopup', 'dialog');
    document.querySelector('.rail').insertBefore(prompt, other);

    var box = document.createElement('dialog');
    box.className = 'console';
    box.setAttribute('aria-label', german ? 'Konsole' : 'Console');
    box.innerHTML = '<div class="console-out" role="log"></div><form><label><span aria-hidden="true">&gt;</span>' +
        '<input type="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' + (german ? 'Befehl' : 'Command') + '"></label></form>';
    document.body.append(box);
    var out = box.querySelector('.console-out'), input = box.querySelector('input');

    function print(text, kind) {
        var line = document.createElement('pre');
        if (kind) { line.className = kind; }
        line.textContent = text;
        out.append(line);
        box.scrollTop = box.scrollHeight;
    }
    function load(url) {
        return fetch(url).then(function (r) { if (!r.ok) { throw new Error(r.status); } return r.text(); });
    }
    function cat(name) {
        if (name === 'cow.txt') { return run.cow(); }
        name = name.replace(/\.txt$/, '');
        if (sections.indexOf(name) < 0) { print('cat: ' + (name || '?') + ': ' + (german ? 'nicht gefunden' : 'not found')); return; }
        return load(home).then(function (html) {
            var section = new DOMParser().parseFromString(html, 'text/html').getElementById(name);
            section.querySelectorAll('.note').forEach(function (n) { n.prepend('  '); });
            print(Array.from(section.querySelectorAll('p, .items li')).map(function (n) {
                return n.textContent.replace(/\s+/g, ' ').trim();
            }).join('\n\n'));
        });
    }
    /* EVA mode lives in its own files and loads on demand. */
    function eva(resume) {
        if (window.evaMode) { window.evaMode.toggle(resume); return Promise.resolve(); }
        return new Promise(function (done, fail) {
            var css = document.createElement('link'), js = document.createElement('script');
            function script() { document.head.append(js); }
            js.src = new URL('index_files/eva.js', root);
            js.onload = function () { window.evaMode.toggle(resume); done(); };
            css.onerror = js.onerror = fail;
            if (document.querySelector('link[href$="eva.css"]')) { script(); return; }
            css.rel = 'stylesheet'; css.media = 'screen'; css.href = new URL('index_files/eva.css', root);
            css.onload = script;
            document.head.append(css);
        });
    }
    if (document.documentElement.classList.contains('eva')) {
        eva(true).catch(function () { document.documentElement.classList.remove('eva'); });
    }

    var run = {
        help: function () { print('ls\ncat <file>\nopen cv | theses | linkedin | euastra\n' + (other ? 'lang\n' : '') + 'eva\nclear\nexit'); },
        ls: function (arg) { print(sections.map(function (s) { return s + '.txt'; }).join('  ') + (arg === '-a' ? '  cow.txt' : '')); },
        cat: cat,
        open: function (arg) {
            var to = { cv: new URL('cv.html', home), theses: new URL('theses.html', home), linkedin: 'https://www.linkedin.com/in/dionis-ramadani', euastra: 'https://euastra.at' }[arg];
            if (to) { location.href = to; } else { print('open cv | theses | linkedin | euastra'); }
        },
        lang: function () { location.href = other.href; },
        cow: function () { return load(new URL('cow.txt', root)).then(function (t) { print(t.replace(/^\s*\n|\s+$/g, ''), 'cow'); }); },
        eva: function () { box.close(); return eva(); },
        clear: function () { out.textContent = ''; },
        exit: function () { box.close(); }
    };
    function open() {
        if (box.open) { return; }
        box.showModal();
        if (!out.childNodes.length) { run.help(); }
        input.focus();
    }
    button.addEventListener('click', open);
    prompt.addEventListener('click', open);
    addEventListener('keydown', function (e) {
        if (e.code === 'Backquote' && !e.ctrlKey && !e.metaKey && !e.altKey) {
            e.preventDefault();
            if (box.open) { box.close(); } else { open(); }
        }
    });
    box.addEventListener('click', function (e) { if (e.target === box) { box.close(); } });
    box.querySelector('form').addEventListener('submit', function (e) {
        e.preventDefault();
        var line = input.value.trim(), parts = line.split(/\s+/), name = parts[0].toLowerCase();
        input.value = '';
        if (!line) { return; }
        past.push(line); at = past.length;
        print('> ' + line, 'typed');
        if (names.indexOf(name) < 0) { print(name + ': ' + (german ? 'Befehl nicht gefunden' : 'command not found')); return; }
        Promise.resolve(run[name]((parts[1] || '').toLowerCase())).catch(function () { print(german ? 'nicht verfügbar' : 'not available'); });
    });
    input.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
            e.preventDefault();
            at = Math.max(0, Math.min(past.length, at + (e.key === 'ArrowUp' ? -1 : 1)));
            input.value = past[at] || '';
        } else if (e.key === 'Tab' && !e.shiftKey && input.value) {
            var words = input.value.split(' '), last = words.pop();
            var pool = !words.length ? names : words[0] === 'open' ? ['cv', 'theses', 'linkedin', 'euastra'] : sections;
            var hit = pool.filter(function (n) { return n.indexOf(last) === 0; });
            if (hit.length) { e.preventDefault(); input.value = words.concat(hit[0]).join(' '); }
        }
    });
})();
