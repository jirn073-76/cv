/* EVA mode, the console easter egg. Vanilla re-creations inspired by EVA-UI
   by Soham Waychal (https://www.ff.bio/ui/evangelion), no code copied. */
(function () {
    'use strict';
    var html = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)');
    var LIMIT = 5 * 60 * 1000, on = false, bar, frame = 0, last = 0, painters = [], power;
    var KANJI = { work: '業務', teaching: '教育', research: '研究', security: '保安', personal: '個人', music: '音楽', experience: '経歴', education: '学歴', writing: '著作', more: '資格' };
    var store = {
        get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
        set: function (k, v) { try { if (v === null) { sessionStorage.removeItem(k); } else { sessionStorage.setItem(k, v); } } catch (e) { /* blocked */ } }
    };
    function el(tag, cls, inner) {
        var n = document.createElement(tag);
        if (cls) { n.className = cls; }
        if (inner !== undefined) { n.innerHTML = inner; }
        return n;
    }
    /* Full-screen alarm: a honeycomb of warning tiles */
    function emergency(kanji, tile, then) {
        var layer = el('div', 'ev-alarm'), tiles = '';
        layer.setAttribute('role', 'status');
        var cols = Math.ceil(innerWidth / 150) + 1, rows = Math.ceil(innerHeight / 130) + 1;
        for (var r = 0; r < rows; r++) {
            for (var c = 0; c < cols; c++) {
                tiles += '<i style="left:' + (c * 150 - (r % 2) * 75) + 'px;top:' + (r * 130 - 40) + 'px;animation-delay:' + (still.matches ? 0 : (c + r) * 45) + 'ms"><b lang="ja">' + tile + '</b></i>';
            }
        }
        layer.innerHTML = '<div aria-hidden="true">' + tiles + '</div><p><strong lang="ja">' + kanji + '</strong></p>';
        document.body.append(layer);
        setTimeout(then, still.matches ? 300 : 1100);
        setTimeout(function () { layer.classList.add('gone'); }, still.matches ? 700 : 1700);
        setTimeout(function () { layer.remove(); }, 2300);
    }
    function toast(text, kanji) {
        document.querySelectorAll('.ev-toast').forEach(function (t) { t.remove(); });
        var t = el('p', 'ev-toast', '<b lang="ja">' + kanji + '</b> ' + text);
        t.setAttribute('role', 'status');
        document.body.append(t);
        setTimeout(function () { t.remove(); }, 3200);
    }

    function buildBar() {
        bar = el('div', 'ev-hud', '<b lang="ja">起動中</b><span class="ev-mini">5:00</span><button type="button" class="ev-eject">Eject <span lang="ja">射出</span></button>');
        document.body.prepend(bar);
        bar.querySelector('.ev-eject').addEventListener('click', function () { api.toggle(); });
    }

    /* Surveillance window: a small grey pixel cat on a synthwave evening, with
       swallows on the power lines. The cat follows the pointer, jumps when
       clicked, naps, and mans its station whenever the alarm goes off. */
    function catCam() {
        var ROWS = 63, PX = 4, HORIZON = 45, GROUND = 57, SEAT = 6;
        var cam = el('div', 'ev-cam', '<p><span lang="ja">監視映像</span><output></output></p><canvas aria-hidden="true"></canvas>');
        document.querySelector('.hero, .plain').append(cam);
        var view = cam.querySelector('canvas'), ctx = view.getContext('2d'), out = cam.querySelector('output');
        var scene = document.createElement('canvas'), g = scene.getContext('2d');
        var PAL = { K: '#2a2433', G: '#a3a4a8', D: '#6e7178', W: '#f4f4f6', P: '#ee9aa6', E: '#1d1a24', N: '#3d4f9c', R: '#ff7a6b', Y: '#ffc24a', C: '#fff6e6', L: '#d9a05a' };
        var WHITE = { N: '#dfe4ee', R: '#fff6e6' };
        var SPRITES = {
            head: [".KK.......KK.", "KGPK.....KPGK", "KGPGKKKKKGPGK", "KGGGDGDGDGGGK", "KGGGGGGGGGGGK", "KGGGGGGGGGGGK", "KGGGGGGGGGGGK", "KGGGWWPWWGGGK", ".KGGWWWWWGGK.", "..KKKKKKKKK.."],
            walk1: [".KK..............", "KGGK.............", "KGDK.............", "KGGK.KKKKKKKKK...", ".KGGKGDGGDGGGGK..", ".KGGGGDGGDGGGGK..", "..KGGGGGGGGGGGK..", "..KGGGGGGGGGWWK..", "..KGGKDDKKDKGGK..", ".KGGK.KDK.KDKGGK.", ".KWWK.KKK.KKKWWK.", ".KKKK........KKKK"],
            walk2: ["..KK.............", ".KGGK............", ".KDGK............", ".KGGKKKKKKKKKK...", ".KGGKGDGGDGGGGK..", ".KGGGGDGGDGGGGK..", "..KGGGGGGGGGGGK..", "..KGGGGGGGGGWWK..", "..KKGGKDKKDKGGK..", "...KGGKDK.KDKGGK.", "...KWWKKK.KKKWWK.", "...KKKK......KKKK"],
            walk3: [".KK..............", "KGGK.............", "KGDK.............", "KGGK.KKKKKKKKK...", ".KGGKGDGGDGGGGK..", ".KGGGGDGGDGGGGK..", "..KGGGGGGGGGGGK..", "..KGGGGGGGGGWWK..", "..KDKKGGKKGGKDK..", "..KDK.KGGKGGKKDK.", "..KKK.KWWKWWKKKK.", "......KKKKKKK...."],
            jump: ["KK...............", "KGK..............", "KGDK.............", ".KGK.KKKKKKKKK...", ".KGGKGDGGDGGGGK..", ".KGGGGDGGDGGGGK..", "..KGGGGGGGGGGGKK.", ".KGGGGGGGGGGWWGGK", "KGGKKKKKKKKKKKWWK", "KWWK..........KKK", "KKKK............."],
            sit: ["..KKKKKKKKK.......", ".KGGDGWWWGDGK.....", ".KGGGGWWWGGGK.....", "KGGDGGWWWGGDGK.KK.", "KGGGGGWWWGGGGKKGGK", "KGGGGKWWWKGGGGGGDK", "KGGWWKWWWKWWGGGDK.", ".KKKKKKKKKKKKKKK.."],
            work1: ["...KKKKKK....", "..KGDGGGGKKKK", "..KGDGGGGGGWK", "..KGGGGGGGGWK", "..KGDGGGGKKKK", ".KKGDGGGGK...", "KGKGGGGGGK...", "KDGKGGGWWK...", ".KKKKKKKKK..."],
            work2: ["...KKKKKK....", "..KGDGGGGK...", "..KGDGGGGKKKK", "..KGGGGGGGGWK", "..KGDGGGGGGWK", ".KKGDGGGGKKKK", "KGKGGGGGGK...", "KDGKGGGWWK...", ".KKKKKKKKK..."],
            sleep: [".........KKKKKKK......", ".KK..KK.KGGDGGDGKK....", "KGPKKGPKGGGDGGDGGGK...", "KGPGGGPGGGGGGGGGDGGK..", "KGGGGGGGGKGGGGGGDGGGK.", "KGKKGGKKGGKGGGGGGGDGK.", "KGGGGGGGGGKGGGDGGGDGGK", "KPGGWPWGGKGGGGDGGGGGGK", ".KGGWWWGKKKKKKKKGGDGGK", ".KWWKKWWKGGDGGDGKGGGK.", "..KKKKKKKKKKKKKKKKKK.."],
            perch: ["...KKK..", "..KNNEKY", "..KNRRK.", ".KNNCCK.", ".KNNCK..", "KNNKL...", "KNK.....", "KK......"],
            fly1: ["..KK.......", "..KNK......", "...KNK.....", "...KNNKKKK.", "KKKKNNNNEKY", "KNNNNCCCRK.", ".KKKKKKKK.."],
            fly2: ["KKKKKKKKKK.", "KNNNNNNNEKY", ".KKKNNCCRK.", "...KNNKKK..", "...KNK.....", "..KNK......", "..KK......."],
            zed: ["WWWW", "..W.", ".W..", "WWWW"],
            note: [".WW", ".W.", ".W.", "WW.", "WW."],
            heart: [".R.R.", "RRRRR", ".RRR.", "..R.."]
        };
        var LABEL = { walk: '歩行', sit: '待機', sleep: '睡眠', jump: '跳躍', work: '戦闘配置' };
        var cat = { x: 20, y: 0, vy: 0, goal: 0, face: 1, step: 0, rest: 0, mode: 'walk' };
        var W = 150, desk = 120, before = 0, clock = 1, alarm = 5, calm = 0, glad = 0, chased = false;
        var birds = [[0.24, 0, 'w'], [0.31, 0, 'b'], [0.47, 1, 'b'], [0.55, 1, 'w'], [0.66, 0, 'b']].map(function (d, i) {
            return { at: d[0], wire: d[1], kind: d[2], x: -12 - i * 10, y: 8, face: 1, hop: 0, sing: 0, wait: 2 + i * 1.7, fly: true };
        });

        function px(col, x, y, w, h) { g.fillStyle = col; g.fillRect(x, y, w, h); }
        function stamp(name, x, y, swap) {
            SPRITES[name].forEach(function (row, r) {
                for (var c = 0; c < row.length; c++) {
                    var col = (swap && swap[row[c]]) || PAL[row[c]];
                    if (col) { g.fillStyle = col; g.fillRect(x + c, y + r, 1, 1); }
                }
            });
        }

        /* Sky, banded sun, skyline and the grid rolling towards the viewer */
        function wireY(n, x) { var span = W * 0.56, u = ((x - W * 0.16) % span + span) % span / span; return Math.round(6 + n * 5 + Math.sin(u * Math.PI) * 3); }
        function backdrop(t, hot) {
            var sky = hot ? ['#1d0612', '#35091c', '#560e26', '#7d1530', '#a81d38', '#cf2f40', '#e8504a'] : ['#24104f', '#3a1466', '#5a1a78', '#8a2380', '#bf3574', '#ee5a63', '#ff8f5e'];
            var near = hot ? '#ff5c5c' : '#ff4fd8', far = hot ? '#7a2032' : '#7d2a8e', dark = hot ? '#14040c' : '#0c0520';
            sky.forEach(function (c, i) { px(c, 0, Math.round(i * HORIZON / sky.length), W, HORIZON); });
            for (var i = 0; i < 14; i++) {
                if (Math.sin(t * 2.2 + i * 1.7) > -0.4) { px(i % 4 ? '#b9a3f0' : '#ffffff', (i * 53 + 17) % W, (i * 29 + 2) % 16, 1, 1); }
            }
            /* the sun, with slats that keep sinking */
            var cx = Math.round(W * 0.42), cy = HORIZON - 14, rad = 16, shift = t * 4;
            for (var yy = -rad; yy <= rad; yy++) {
                var half = Math.round(Math.sqrt(rad * rad - yy * yy)), band = ((yy - shift) % 6 + 6) % 6;
                if (yy > -6 && band < 1 + (yy + 6) / 9) { continue; }
                px(yy < -7 ? (hot ? '#ffd9c9' : '#ffe66d') : yy < 3 ? (hot ? '#ffb39e' : '#ffb14e') : (hot ? '#ff8c8c' : '#ff5e8a'), cx - half, cy + yy, half * 2 + 1, 1);
            }
            for (var b = 0; b * 6 < W; b++) {
                var h = 2 + (b * 37 % 7) + (b % 5 === 2 ? 4 : 0);
                px(hot ? '#22060f' : '#1b0b3a', b * 6, HORIZON - h, 5, h);
                if (h > 6) { px(hot ? '#ff8c8c' : '#ff9de0', b * 6 + 1 + b % 3, HORIZON - h + 2, 1, 1); px(hot ? '#ff8c8c' : '#ffe66d', b * 6 + 3 - b % 2, HORIZON - h + 4, 1, 1); }
            }
            /* the grid rolls towards the viewer */
            px(dark, 0, HORIZON, W, ROWS - HORIZON);
            var depth = ROWS - HORIZON, phase = t * 0.7 % 1;
            for (var c = -8; c <= 8; c++) {
                for (var y = HORIZON + 1; y < ROWS; y++) {
                    var x0 = W / 2 + c * W * (0.022 + (y - HORIZON) / depth * 0.062), x1 = W / 2 + c * W * (0.022 + (y + 1 - HORIZON) / depth * 0.062);
                    px(y - HORIZON < 5 ? far : near, Math.round(Math.min(x0, x1)), y, Math.max(1, Math.round(Math.abs(x1 - x0))), 1);
                }
            }
            for (var k = 0; k < 4; k++) { var p = (k + phase) / 4, gy = HORIZON + Math.round(depth * p * p); if (gy > HORIZON + 2) { px(gy - HORIZON < 5 ? far : near, 0, gy, W, 1); } }
            px(near, 0, HORIZON, W, 1);
            for (var n = 0; n < 2; n++) { for (var x = 0; x < W; x++) { px(dark, x, wireY(n, x), 1, 1); } }
            [0.16, 0.72].forEach(function (f) { var x = Math.round(W * f); px(dark, x, 3, 2, HORIZON - 3); px(dark, x - 5, 5, 12, 1); px(dark, x - 4, 10, 10, 1); });
        }
        function station(t, hot) {
            var f = GROUND, tone = hot ? '#ff4038' : '#55e3a1', flash = hot && t % 0.9 < 0.5;
            px(PAL.K, desk - 18, f - SEAT, 12, 2); px('#8b929c', desk - 17, f - SEAT, 10, 1); px(PAL.K, desk - 13, f - 4, 2, 4); px(PAL.K, desk - 16, f - 1, 8, 1);
            px(PAL.K, desk, f - 12, 22, 12); px('#596270', desk + 1, f - 11, 20, 10); px('#39414d', desk + 3, f - 8, 16, 5);
            for (var i = 0; i < 4; i++) { px(Math.floor(t * 3 + i * 1.7) % 3 ? '#5a6472' : tone, desk + 4 + i * 4, f - 6, 2, 1); }
            px(PAL.K, desk - 3, f - 15, 27, 3); px('#8b929c', desk - 2, f - 14, 25, 1);
            px(PAL.K, desk - 2, f - 17, 9, 2); px('#d9dce0', desk - 1, f - 17, 7, 1);
            px(PAL.K, desk + 13, f - 17, 3, 2); px(PAL.K, desk + 6, f - 30, 17, 13); px('#8b929c', desk + 7, f - 29, 15, 11); px(flash ? '#7a1512' : '#10201a', desk + 8, f - 28, 13, 9);
            if (hot) { px(flash ? '#ffffff' : '#ff4038', desk + 14, f - 27, 2, 5); px(flash ? '#ffffff' : '#ff4038', desk + 14, f - 21, 2, 1); }
            else { for (var x = 0; x < 13; x++) { px(tone, desk + 8 + x, f - 24 + Math.round(Math.sin(x * 0.7 + t * 4) * 3), 1, 1); } }
        }
        function face(x, y, eyes) {
            stamp('head', x, y);
            if (eyes === 'open') { px(PAL.E, x + 3, y + 5, 1, 2); px(PAL.E, x + 9, y + 5, 1, 2); }
            else if (eyes === 'shut') { px(PAL.E, x + 2, y + 6, 3, 1); px(PAL.E, x + 8, y + 6, 3, 1); }
            else { [2, 8].forEach(function (e) { px(PAL.E, x + e + 1, y + 5, 1, 1); px(PAL.E, x + e, y + 6, 1, 1); px(PAL.E, x + e + 2, y + 6, 1, 1); }); }
            px(PAL.P, x + 1, y + 7, 1, 1); px(PAL.P, x + 11, y + 7, 1, 1);
        }
        function feet() { return GROUND - (cat.mode === 'work' ? SEAT : 0) - Math.round(cat.y); }
        function drawCat(t) {
            var eyes = glad > 0 ? 'glad' : t % 4.2 < 0.16 ? 'shut' : 'open', x = Math.round(cat.x), y = feet();
            g.save(); g.translate(x, 0); g.scale(cat.face, 1);
            if (cat.mode === 'sleep') { stamp('sleep', -11, y - 11); }
            else if (cat.mode === 'sit') { stamp('sit', -8, y - 8); face(-6, y - 17, eyes); }
            else if (cat.mode === 'work') { stamp(Math.sin(t * (alarm > 0 ? 22 : 9)) > 0 ? 'work1' : 'work2', -6, y - 9); face(-5, y - 18, eyes); }
            else if (cat.mode === 'jump') { stamp('jump', -8, y - 11); face(-1, y - 17, 'glad'); }
            else { var n = Math.floor(cat.step) % 4; stamp(['walk1', 'walk2', 'walk3', 'walk2'][n], -8, y - 12); face(-1, y - 18 + n % 2, eyes); }
            g.restore();
            if (cat.mode === 'sleep') { for (var z = 0, q = Math.floor(t * 1.4) % 3; z <= q; z++) { stamp('zed', x - cat.face * 9 + z * 4, y - 17 - z * 5); } }
            if (glad > 0) { stamp('heart', x + 8, y - 24 - Math.round((2 - glad) * 3)); }
        }
        function drawBird(o, t) {
            var swap = o.kind === 'w' ? WHITE : null, x = Math.round(o.x), y = Math.round(o.y - o.hop);
            g.save(); g.translate(x, 0); g.scale(o.face, 1);
            if (o.fly) { stamp(Math.sin(t * 20 + o.at * 40) > 0 ? 'fly1' : 'fly2', -6, y - 5, swap); } else { stamp('perch', -3, y - 6, swap); }
            g.restore();
            if (o.sing > 0) { stamp('note', x + o.face * 7, y - 14 - Math.round((1.4 - o.sing) * 3)); }
        }
        function reticle(x0, y0, x1, y1, col) {
            [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]].forEach(function (p) {
                px(col, p[2] > 0 ? p[0] : p[0] - 2, p[1], 3, 1); px(col, p[0], p[3] > 0 ? p[1] : p[1] - 2, 1, 3);
            });
        }

        function post() { return desk - 7; }
        function moveBird(o, i, dt, t) {
            var tx = Math.round(W * o.at), ty = wireY(o.wire, tx);
            if (alarm > 0) { tx += 50; ty = -24 - i * 5; }
            else if (i === 1 && cat.mode === 'sleep') { tx = Math.round(cat.x) + cat.face * 3; ty = GROUND - 10; }
            else if (i === 2) { tx = desk + 14; ty = GROUND - 30; }
            var dx = tx - o.x, dy = ty - o.y, d = Math.hypot(dx, dy);
            o.sing = Math.max(0, o.sing - dt);
            if (d > 0.5) {
                var v = Math.min(d, (alarm > 0 ? 62 : 30) * dt);
                o.fly = true; o.hop = 0; if (Math.abs(dx) > 1) { o.face = dx > 0 ? 1 : -1; }
                o.x += dx / d * v; o.y += dy / d * v;
            } else {
                o.x = tx; o.y = ty; o.fly = false; o.wait -= dt; o.hop = o.wait < 0.2 && o.wait > 0 ? 1 : 0;
                if (o.wait <= 0) { o.wait = 1.6 + Math.random() * 4; if (Math.random() < 0.5) { o.face *= -1; } else { o.sing = 1.4; } }
            }
        }
        function move(dt) {
            glad = Math.max(0, glad - dt);
            if (alarm > 0) {
                if (cat.mode === 'work') { alarm -= dt; if (alarm <= 0) { alarm = 0; calm = 24 + Math.random() * 14; glad = 2; cat.rest = 6; } }
                else if (cat.mode !== 'jump') { cat.mode = 'walk'; cat.goal = post(); }
            } else { calm -= dt; if (calm <= 0) { alarm = 4.5; } }
            if (cat.mode === 'jump') {
                cat.y += cat.vy * dt; cat.vy -= 130 * dt;
                if (cat.y <= 0) { cat.y = 0; cat.mode = 'sit'; cat.rest = 2; }
            } else if (cat.mode === 'walk') {
                var gap = cat.goal - cat.x;
                if (Math.abs(gap) < 1) {
                    if (cat.goal === post()) { cat.x = post(); cat.mode = 'work'; cat.face = 1; cat.rest = 8 + Math.random() * 5; } else { cat.mode = 'sit'; cat.rest = 3 + Math.random() * 3; }
                } else { cat.face = gap > 0 ? 1 : -1; var v = Math.min(Math.abs(gap), (alarm > 0 ? 46 : chased ? 26 : 13) * dt); cat.x += cat.face * v; cat.step += v * 0.45; }
            } else if (alarm <= 0) {
                cat.rest -= dt;
                if (cat.rest <= 0) {
                    chased = false;
                    if (cat.mode === 'sit' && Math.random() < 0.5) { cat.mode = 'sleep'; cat.rest = 9 + Math.random() * 6; }
                    else { cat.goal = cat.mode !== 'work' && Math.random() < 0.5 ? post() : 14 + Math.random() * Math.max(4, post() - 30); cat.mode = 'walk'; }
                }
            }
        }
        function at(e) { return e.offsetX / PX; }
        view.addEventListener('pointermove', function (e) {
            var x = at(e);
            if (alarm > 0 || cat.mode === 'jump' || x > desk - 6 || Math.abs(x - cat.x) < 18) { return; }
            cat.goal = Math.max(14, Math.min(post() - 12, x)); cat.mode = 'walk'; chased = true;
        });
        view.addEventListener('pointerdown', function (e) {
            if (at(e) > desk - 4) { if (alarm <= 0) { alarm = 4.5; } } else { glad = 1.4; if (cat.mode !== 'jump' && cat.mode !== 'work') { cat.vy = 52; cat.mode = 'jump'; } }
        });

        painters.push(function (ms) {
            var r = devicePixelRatio || 1, w = view.clientWidth, h = view.clientHeight;
            if (!w) { return; }
            if (view.width !== Math.round(w * r)) { view.width = Math.round(w * r); view.height = Math.round(h * r); }
            W = Math.ceil(w / PX); desk = W - 26;
            if (scene.width !== W) { scene.width = W; scene.height = ROWS; }
            var dt = Math.min(0.1, (ms - before) / 1000), hot; before = ms;
            if (still.matches) {
                cat.mode = 'work'; cat.x = post(); alarm = 0;
                birds.forEach(function (o, i) { o.x = i === 2 ? desk + 14 : Math.round(W * o.at); o.y = i === 2 ? GROUND - 30 : wireY(o.wire, o.x); o.fly = false; });
            } else { clock += dt; move(dt); birds.forEach(function (o, i) { moveBird(o, i, dt, clock); }); }
            hot = alarm > 0;
            backdrop(clock, hot); station(clock, hot); drawCat(clock);
            birds.forEach(function (o) { drawBird(o, clock); });
            var x = Math.round(cat.x), y = feet();
            reticle(x - 15, y - (cat.mode === 'sleep' ? 14 : 21), x + 15, y + 1, hot ? '#ff4038' : '#fff3dc');
            ctx.setTransform(r, 0, 0, r, 0, 0); ctx.imageSmoothingEnabled = false;
            ctx.drawImage(scene, 0, 0, W * PX, ROWS * PX);
            cam.classList.toggle('hot', hot);
            var text = (hot ? '警報' : 'X ' + String(x).padStart(3, '0')) + ' ' + LABEL[cat.mode];
            if (out.textContent !== text) { out.textContent = text; }
        });
    }

    /* Five minutes on the internal battery, as it should be. */
    function left() { return power.ext ? power.left : Math.max(0, power.end - Date.now()); }
    function clock() {
        if (!on) { return; }
        var ms = left(), s = Math.floor(ms / 1000), pad = function (n) { return String(n).padStart(2, '0'); };
        bar.querySelector('.ev-mini').textContent = Math.floor(s / 60) + ':' + pad(s % 60);
        if (ms <= 0) { shutdown(); return; }
        setTimeout(clock, still.matches ? 1000 : 50);
    }

    function paint(ms) { painters.forEach(function (p) { p(ms); }); }
    function loop(ms) {
        if (!on) { return; }
        if (ms - last > 32) { last = ms; paint(ms); }
        if (!still.matches) { frame = requestAnimationFrame(loop); }
    }

    function start() {
        on = true;
        html.classList.add('eva');
        try {
            document.querySelectorAll('main section h2').forEach(function (h) {
                var k = el('span', 'ev-kanji', KANJI[h.parentNode.id] || '論文'); k.lang = 'ja'; k.setAttribute('aria-hidden', 'true'); h.append(k);
            });
            buildBar();
            catCam();
            clock();
            dispatchEvent(new Event('themechange'));
            frame = requestAnimationFrame(loop);
        } finally { html.classList.add('ev-ready'); }
    }
    function stop() {
        on = false;
        cancelAnimationFrame(frame);
        painters = [];
        document.querySelectorAll('.ev-hud, .ev-cam, .ev-kanji, .ev-toast').forEach(function (n) { n.remove(); });
        bar = null;
        html.classList.remove('eva', 'ev-ready');
        store.set('eva', null);
        dispatchEvent(new Event('themechange'));
    }
    function shutdown() { on = false; store.set('eva', null); emergency('活動限界', '警戒', stop); }

    var api = window.evaMode = {
        toggle: function (resume) {
            if (on) { stop(); return; }
            if (resume) {
                try { power = JSON.parse(store.get('eva')); } catch (e) { power = null; }
                if (!power || (!power.ext && power.end <= Date.now())) { store.set('eva', null); html.classList.remove('eva'); return; }
                start();
                return;
            }
            power = { ext: false, end: Date.now() + LIMIT, left: LIMIT };
            store.set('eva', JSON.stringify(power));
            scrollTo(0, 0);
            emergency('総員第一種戦闘配置', '警戒', function () { start(); toast('Launch', '発進'); });
        }
    };
})();
