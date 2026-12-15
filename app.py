from datetime import date, datetime, timedelta
import hashlib
import time
import extra_streamlit_components as stx
import pandas as pd
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
import streamlit as st
import streamlit.components.v1 as components

# 1. Konfiguracja strony (z własną ikoną)
st.set_page_config(
    page_title="Mieszkanie Babci — Panel Inwestycji",
    page_icon=":material/home:",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# 2. Ikony wektorowe SVG
SVG_HOME = '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>'
SVG_HOME_LG = '<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>'
SVG_LOCK_SM = '<svg xmlns="http://www.w3.org/2000/svg" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'
SVG_WALLET = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>'
SVG_GAUGE = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>'
SVG_WRENCH = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#a855f7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>'
SVG_CHART = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>'
SVG_LIST = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>'
SVG_SHIELD = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
SVG_SHIELD_SM = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
SVG_FILE_SM = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>'
SVG_CHECK_SM = '<svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
SVG_ALERT_SM = '<svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
SVG_CLOCK = '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right:4px; vertical-align:-1px;"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
SVG_ARROW_UP = '<svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/></svg>'
SVG_ARROW_DOWN = '<svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/></svg>'
SVG_BOLT = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#fbbf24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>'
SVG_DROP = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/></svg>'
SVG_FLAME = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#fb923c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>'

POLISH_MONTHS = {
    1: "Styczeń",
    2: "Luty",
    3: "Marzec",
    4: "Kwiecień",
    5: "Maj",
    6: "Czerwiec",
    7: "Lipiec",
    8: "Sierpień",
    9: "Wrzesień",
    10: "Październik",
    11: "Listopad",
    12: "Grudzień",
}

IS_WINTER = date.today().month in (11, 12, 1, 2)


def fmt_zl(val, decimals=2):
    return f"{val:,.{decimals}f} zł".replace(",", " ")


def fmt_num(val, decimals=2):
    return f"{val:,.{decimals}f}".replace(",", " ")


def fmt_days(n):
    n_abs = abs(int(n))
    return "1 dzień" if n_abs == 1 else f"{n_abs} dni"


# 3. Silnik śniegu (sezonowy: XI-II auto, kafelki + zaspa + bałwan) + ikona PWA/Favicon + GSAP
def render_snow_and_animations(mode="dashboard", run_gsap=True, is_winter=IS_WINTER):
    gsap_block = (
        r"""
    function runGsapCounters() {
        const parentDoc = window.parent.document;
        const counters = parentDoc.querySelectorAll('.gsap-counter');
        counters.forEach((el, idx) => {
            if (el.dataset.animated === "true") return;
            el.dataset.animated = "true";
            const target = parseFloat(el.getAttribute('data-target') || '0');
            const decimals = parseInt(el.getAttribute('data-decimals') || '2', 10);
            const suffix = el.getAttribute('data-suffix') || '';
            const obj = { val: 0 };
            gsap.to(obj, {
                val: target,
                duration: 1.35,
                delay: idx * 0.04,
                ease: "power3.out",
                onUpdate: function() {
                    const parts = obj.val.toFixed(decimals).split('.');
                    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, " ");
                    el.innerText = parts.join('.') + suffix;
                }
            });
        });
    }
    setTimeout(runGsapCounters, 90);
        """
        if run_gsap
        else ""
    )

    html_code = (
        r"""
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
    <script>
    __GSAP_BLOCK__

    // Własna ikona aplikacji dla kart przeglądarki i skrótu na ekranie głównym telefonu
    (function injectAppIcon() {
        const parentDoc = window.parent.document;
        if (parentDoc.getElementById('mieszkanie-app-icon-link')) return;
        try {
            const c = document.createElement('canvas');
            c.width = 192;
            c.height = 192;
            const g = c.getContext('2d');

            const bg = g.createLinearGradient(0, 0, 192, 192);
            bg.addColorStop(0, '#0f172a');
            bg.addColorStop(1, '#064e3b');
            g.fillStyle = bg;
            g.beginPath();
            g.roundRect(0, 0, 192, 192, 42);
            g.fill();

            g.strokeStyle = 'rgba(52, 211, 153, 0.55)';
            g.lineWidth = 6;
            g.beginPath();
            g.roundRect(6, 6, 180, 180, 38);
            g.stroke();

            // Ikona domku
            g.strokeStyle = '#34d399';
            g.lineWidth = 11;
            g.lineCap = 'round';
            g.lineJoin = 'round';
            g.beginPath();
            g.moveTo(46, 94);
            g.lineTo(96, 48);
            g.lineTo(146, 94);
            g.stroke();

            g.beginPath();
            g.moveTo(58, 86);
            g.lineTo(58, 144);
            g.lineTo(134, 144);
            g.lineTo(134, 86);
            g.stroke();

            g.strokeStyle = '#38bdf8';
            g.beginPath();
            g.moveTo(82, 144);
            g.lineTo(82, 108);
            g.lineTo(110, 108);
            g.lineTo(110, 144);
            g.stroke();

            const pngUrl = c.toDataURL('image/png');
            ['icon', 'shortcut icon', 'apple-touch-icon'].forEach(function(rel, idx) {
                const link = parentDoc.createElement('link');
                if (idx === 0) link.id = 'mieszkanie-app-icon-link';
                link.rel = rel;
                link.type = 'image/png';
                link.href = pngUrl;
                parentDoc.head.appendChild(link);
            });
        } catch (e) {}
    })();

    (function initParentSnow() {
        const parentWin = window.parent;
        const parentDoc = parentWin.document;
        const targetMode = "__SNOW_MODE__";

        if (parentDoc.getElementById('mieszkanie-snow-script-v9')) {
            if (typeof parentWin.__setSnowMode === 'function') {
                parentWin.__setSnowMode(targetMode);
            }
            return;
        }

        if (typeof parentWin.__stopMieszkanieSnow === 'function') {
            parentWin.__stopMieszkanieSnow();
        }
        [
            'mieszkanie-snow-script',
            'mieszkanie-snow-script-v2',
            'mieszkanie-snow-script-v3',
            'mieszkanie-snow-script-v4',
            'mieszkanie-snow-script-v5',
            'mieszkanie-snow-script-v6',
            'mieszkanie-snow-script-v7',
            'mieszkanie-snow-script-v8',
            'snow-toggle-widget',
            'snow-canvas-overlay',
            'snow-widget-styles'
        ].forEach(function(id) {
            var oldEl = parentDoc.getElementById(id);
            if (oldEl) oldEl.remove();
        });

        const script = parentDoc.createElement('script');
        script.id = 'mieszkanie-snow-script-v9';
        script.textContent = `
        (function() {
            if (document.getElementById('snow-toggle-widget')) return;

            var style = document.createElement('style');
            style.id = 'snow-widget-styles';
            style.textContent = [
                '#snow-canvas-overlay {',
                '  position: fixed; top: 0; left: 0; right: 0; bottom: 0;',
                '  width: 100%; height: 100%;',
                '  pointer-events: none; z-index: 99990;',
                '  opacity: 0; transition: opacity 0.45s ease;',
                '  background: transparent;',
                '}',
                '#snow-canvas-overlay.snow-behind {',
                '  z-index: 0;',
                '}',
                '#snow-toggle-widget {',
                '  position: fixed; bottom: 16px; left: 16px; z-index: 99999;',
                '  display: none; align-items: center; gap: 8px;',
                '  background: rgba(15, 23, 42, 0.88);',
                '  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);',
                '  border: 1px solid rgba(255, 255, 255, 0.14);',
                '  color: #cbd5e1; font-family: "Plus Jakarta Sans", sans-serif;',
                '  font-size: 12px; font-weight: 700; letter-spacing: 0.02em;',
                '  padding: 7px 11px 7px 10px; border-radius: 999px;',
                '  cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent;',
                '  box-shadow: 0 8px 24px -6px rgba(0, 0, 0, 0.65);',
                '  transition: border-color 0.25s ease, color 0.25s ease, transform 0.2s ease, box-shadow 0.25s ease;',
                '}',
                '#snow-toggle-widget:hover {',
                '  transform: translateY(-2px); border-color: rgba(56, 189, 248, 0.5);',
                '}',
                '#snow-toggle-widget.active {',
                '  border-color: rgba(56, 189, 248, 0.65); color: #f8fafc;',
                '  box-shadow: 0 8px 26px -4px rgba(56, 189, 248, 0.32);',
                '}',
                '#snow-toggle-widget .snow-ico {',
                '  display: inline-flex; transition: transform 0.6s ease, color 0.25s ease; color: #94a3b8;',
                '}',
                '#snow-toggle-widget.active .snow-ico {',
                '  color: #38bdf8; transform: rotate(180deg);',
                '}',
                '#snow-toggle-widget .snow-track {',
                '  position: relative; width: 30px; height: 17px;',
                '  background: #334155; border-radius: 999px;',
                '  transition: background 0.25s ease;',
                '}',
                '#snow-toggle-widget.active .snow-track {',
                '  background: linear-gradient(90deg, #0ea5e9, #38bdf8);',
                '}',
                '#snow-toggle-widget .snow-knob {',
                '  position: absolute; top: 2px; left: 2px;',
                '  width: 13px; height: 13px; border-radius: 50%;',
                '  background: #f8fafc; box-shadow: 0 1px 3px rgba(0,0,0,0.4);',
                '  transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);',
                '}',
                '#snow-toggle-widget.active .snow-knob {',
                '  transform: translateX(13px);',
                '}'
            ].join(' ');
            document.head.appendChild(style);

            var canvas = document.createElement('canvas');
            canvas.id = 'snow-canvas-overlay';
            document.body.prepend(canvas);
            var ctx = canvas.getContext('2d');

            var btn = document.createElement('button');
            btn.id = 'snow-toggle-widget';
            btn.type = 'button';
            btn.setAttribute('aria-label', 'Przełącz efekt padającego śniegu');
            btn.innerHTML =
                '<span class="snow-ico">' +
                '<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">' +
                '<line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/>' +
                '<path d="m20 16-4-4 4-4"/><path d="m4 8 4 4-4 4"/>' +
                '<path d="m16 4-4 4-4-4"/><path d="m8 20 4-4 4 4"/>' +
                '</svg></span>' +
                '<span>Śnieg</span>' +
                '<span class="snow-track"><span class="snow-knob"></span></span>';
            document.body.appendChild(btn);

            var STEP = 4;
            var CARD_STEP = 6;
            var W = 0, H = 0, dpr = 1;
            var MAX_H = 38;
            var cols = 10;
            var heights = new Float32Array(cols);
            var flakes = [];
            var puffs = [];
            var rafId = null;
            var lastTime = 0;
            var totalTime = 0;
            var frameCount = 0;
            var currentMode = "__SNOW_MODE__";
            var isWinter = __IS_WINTER__;
            var prefKey = isWinter ? 'mieszkanie_snow_winter' : 'mieszkanie_snow_offseason';
            var userPref = isWinter;
            var stopped = false;

            var cardSnowMap = new WeakMap();
            var trackedCards = [];
            var lastCardScan = 0;

            var story = null;
            function resetStory() {
                story = {
                    phase: 'wait_snow',
                    t: 0,
                    ballAngle: 0,
                    prevBallX: 0,
                    hasB1: false,
                    hasB2: false,
                    hasB3: false,
                    b1Bounce: 0,
                    b2Bounce: 0,
                    b3Bounce: 0,
                    armsProg: 0,
                    faceProg: 0,
                    hatProg: 0,
                    hatLanded: false
                };
            }
            resetStory();

            try {
                var savedPref = localStorage.getItem(prefKey);
                if (savedPref === '1') userPref = true;
                else if (savedPref === '0') userPref = false;
            } catch (e) {}

            function isSnowActive() {
                if (stopped) return false;
                if (currentMode === 'login') return isWinter;
                return userPref;
            }

            function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
            function lerp(a, b, t) { return a + (b - a) * t; }
            function easeInOutQuad(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
            function easeOutBack(t) {
                var c1 = 1.70158, c3 = c1 + 1;
                return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
            }
            function easeOutBounce(t) {
                var n1 = 7.5625, d1 = 2.75;
                if (t < 1 / d1) {
                    return n1 * t * t;
                } else if (t < 2 / d1) {
                    t -= 1.5 / d1;
                    return n1 * t * t + 0.75;
                } else if (t < 2.5 / d1) {
                    t -= 2.25 / d1;
                    return n1 * t * t + 0.9375;
                } else {
                    t -= 2.625 / d1;
                    return n1 * t * t + 0.984375;
                }
            }

            function spawnPuff(x, y, count, spread) {
                for (var i = 0; i < count; i++) {
                    var ang = -Math.PI * Math.random();
                    var spd = (0.4 + Math.random() * 1.4) * (spread || 1);
                    puffs.push({
                        x: x + (Math.random() - 0.5) * 6,
                        y: y + (Math.random() - 0.5) * 3,
                        vx: Math.cos(ang) * spd,
                        vy: Math.sin(ang) * spd - 0.3,
                        r: 1.4 + Math.random() * 2.2,
                        life: 1.0
                    });
                }
            }

            function makeFlake(randomY) {
                var isMobile = W < 520;
                return {
                    x: Math.random() * W,
                    y: randomY ? Math.random() * H : -6 - Math.random() * 24,
                    r: (isMobile ? 1.5 : 1.4) + Math.random() * 2.5,
                    vy: 52 + Math.random() * 88,
                    vx: (Math.random() - 0.5) * 18,
                    swayAmp: 14 + Math.random() * 26,
                    swaySpeed: 0.7 + Math.random() * 1.1,
                    phase: Math.random() * Math.PI * 2,
                    alpha: 0.48 + Math.random() * 0.5,
                    canLandCard: Math.random() < 0.48
                };
            }

            function initFlakes() {
                var targetCount = Math.min(125, Math.max(68, Math.floor(W / 7.5)));
                flakes = [];
                for (var i = 0; i < targetCount; i++) {
                    flakes.push(makeFlake(true));
                }
            }

            function getViewportSize() {
                var vw = window.visualViewport ? window.visualViewport.width : (canvas.clientWidth || window.innerWidth);
                var vh = window.visualViewport ? window.visualViewport.height : (canvas.clientHeight || window.innerHeight);
                return { w: Math.round(vw), h: Math.round(vh) };
            }

            function resize() {
                var size = getViewportSize();
                if (size.w < 10 || size.h < 10) return;

                var widthChanged = Math.abs(size.w - W) > 20;
                var oldHeights = heights;
                var oldCols = cols;

                W = size.w;
                H = size.h;
                MAX_H = W < 520 ? 28 : 40;
                dpr = Math.min(window.devicePixelRatio || 1, 2);

                canvas.width = Math.round(W * dpr);
                canvas.height = Math.round(H * dpr);
                ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

                if (widthChanged || oldCols <= 10) {
                    cols = Math.ceil(W / STEP) + 2;
                    heights = new Float32Array(cols);
                    if (oldHeights && oldCols > 10) {
                        for (var i = 0; i < cols; i++) {
                            var src = Math.min(oldCols - 1, Math.floor((i / cols) * oldCols));
                            heights[i] = Math.min(MAX_H, oldHeights[src]);
                        }
                    }
                    initFlakes();
                } else {
                    for (var j = 0; j < flakes.length; j++) {
                        if (flakes[j].y > H) flakes[j].y = Math.random() * H * 0.5;
                    }
                }
            }

            window.addEventListener('resize', resize);
            if (window.visualViewport) {
                window.visualViewport.addEventListener('resize', resize);
            }
            resize();

            function driftAt(x) {
                var idx = clamp(Math.round(x / STEP), 0, cols - 1);
                return heights[idx] || 0;
            }

            function smoothHeights() {
                if (cols < 3) return;
                heights[0] = heights[0] * 0.92 + heights[1] * 0.08;
                heights[cols - 1] = heights[cols - 1] * 0.92 + heights[cols - 2] * 0.08;
                for (var i = 1; i < cols - 1; i++) {
                    heights[i] = heights[i] * 0.90 + (heights[i - 1] + heights[i + 1]) * 0.05;
                }
            }

            function scanCardTargets(now) {
                if (now - lastCardScan < 420 && trackedCards.length > 0) return;
                lastCardScan = now;
                var selector = (currentMode === 'login')
                    ? '[data-testid="stForm"]'
                    : '.hero-card, .fin-card';
                trackedCards = Array.prototype.slice.call(document.querySelectorAll(selector));
            }

            function getVisibleCards(now, isMobile) {
                scanCardTargets(now);
                var list = [];
                var isLogin = (currentMode === 'login');
                var inset = isLogin ? 18 : 11;
                var maxCardH = isLogin ? (isMobile ? 12 : 15) : (isMobile ? 9 : 12);

                for (var i = 0; i < trackedCards.length; i++) {
                    var el = trackedCards[i];
                    if (!el || !el.isConnected) continue;
                    var r = el.getBoundingClientRect();
                    if (r.width < 60 || r.height < 30) continue;
                    if (r.top < 4 || r.top > H - 14) continue;

                    var leftX = r.left + inset;
                    var rightX = r.right - inset;
                    var spanW = rightX - leftX;
                    if (spanW < 36) continue;

                    var st = cardSnowMap.get(el);
                    var neededCols = Math.max(8, Math.ceil(spanW / CARD_STEP) + 1);
                    if (!st || Math.abs(st.spanW - spanW) > 14) {
                        var newH = new Float32Array(neededCols);
                        if (st && st.heights.length > 2) {
                            for (var c = 0; c < neededCols; c++) {
                                var src = Math.min(st.heights.length - 1, Math.floor((c / neededCols) * st.heights.length));
                                newH[c] = Math.min(maxCardH, st.heights[src]);
                            }
                        }
                        st = { heights: newH, spanW: spanW, maxVal: 0 };
                        cardSnowMap.set(el, st);
                    }

                    list.push({
                        leftX: leftX,
                        rightX: rightX,
                        spanW: spanW,
                        topY: r.top,
                        maxH: maxCardH,
                        isLogin: isLogin,
                        state: st
                    });
                }
                return list;
            }

            function cardEdgeMask(idx, len) {
                if (len <= 1) return 0;
                var u = idx / (len - 1);
                return Math.pow(Math.sin(u * Math.PI), 0.45);
            }

            function depositOnCard(card, fx, flRadius) {
                var arr = card.state.heights;
                var n = arr.length;
                var step = card.spanW / (n - 1);
                var cIdx = clamp(Math.round((fx - card.leftX) / step), 1, n - 2);
                var localMax = card.maxH * cardEdgeMask(cIdx, n);
                if (arr[cIdx] >= localMax * 0.96) return false;

                var dep = flRadius * (card.isLogin ? 0.85 : 0.72);
                var maxV = card.state.maxVal;
                for (var k = -2; k <= 2; k++) {
                    var ni = cIdx + k;
                    if (ni > 0 && ni < n - 1) {
                        var w = Math.exp(-(k * k) / 2.6);
                        var lim = card.maxH * cardEdgeMask(ni, n);
                        arr[ni] = Math.min(lim, arr[ni] + dep * w);
                        if (arr[ni] > maxV) maxV = arr[ni];
                    }
                }
                arr[0] = 0;
                arr[n - 1] = 0;
                card.state.maxVal = maxV;
                return true;
            }

            function smoothAndDrawCardSnow(visibleCards) {
                var doSmooth = (frameCount % 10 === 0);
                for (var i = 0; i < visibleCards.length; i++) {
                    var c = visibleCards[i];
                    var arr = c.state.heights;
                    var n = arr.length;

                    if (doSmooth && c.state.maxVal > 0.2) {
                        var m = 0;
                        for (var s = 1; s < n - 1; s++) {
                            arr[s] = arr[s] * 0.88 + (arr[s - 1] + arr[s + 1]) * 0.06;
                            if (arr[s] > m) m = arr[s];
                        }
                        arr[0] = 0;
                        arr[n - 1] = 0;
                        c.state.maxVal = m;
                    }

                    if (c.state.maxVal < 0.35) continue;

                    var fadeAlpha = clamp((c.topY - 8) / 28, 0, 1);
                    if (fadeAlpha <= 0.02) continue;

                    var step = c.spanW / (n - 1);
                    var baseY = c.topY + (c.isLogin ? 1.5 : 2.0);

                    ctx.save();
                    ctx.globalAlpha = fadeAlpha;
                    ctx.beginPath();
                    ctx.moveTo(c.leftX, baseY);

                    for (var j = 0; j < n - 1; j++) {
                        var x1 = c.leftX + j * step;
                        var y1 = baseY - arr[j];
                        var x2 = c.leftX + (j + 1) * step;
                        var y2 = baseY - arr[j + 1];
                        ctx.quadraticCurveTo(x1, y1, (x1 + x2) * 0.5, (y1 + y2) * 0.5);
                    }
                    ctx.lineTo(c.rightX, baseY);

                    if (c.isLogin) {
                        ctx.lineTo(c.leftX, baseY);
                    } else {
                        ctx.quadraticCurveTo((c.leftX + c.rightX) * 0.5, baseY + 2.6, c.leftX, baseY);
                    }
                    ctx.closePath();

                    var grad = ctx.createLinearGradient(0, baseY - c.maxH, 0, baseY + 2);
                    grad.addColorStop(0, 'rgba(255, 255, 255, 0.96)');
                    grad.addColorStop(0.65, 'rgba(232, 242, 252, 0.92)');
                    grad.addColorStop(1, 'rgba(186, 230, 253, 0.84)');
                    ctx.shadowColor = 'rgba(186, 230, 253, 0.35)';
                    ctx.shadowBlur = 6;
                    ctx.fillStyle = grad;
                    ctx.fill();
                    ctx.restore();
                }
            }

            function drawSnowball(cx, cy, r, angle, squash) {
                if (r <= 0.8) return;
                var sq = squash || 0;
                var sx = 1 + sq * 0.14;
                var sy = 1 - sq * 0.14;

                ctx.save();
                ctx.translate(cx, cy);
                ctx.scale(sx, sy);

                var g = ctx.createRadialGradient(-r * 0.32, -r * 0.32, r * 0.12, 0, 0, r);
                g.addColorStop(0, 'rgba(255, 255, 255, 0.98)');
                g.addColorStop(0.65, 'rgba(235, 243, 252, 0.94)');
                g.addColorStop(1, 'rgba(190, 212, 234, 0.92)');

                ctx.beginPath();
                ctx.arc(0, 0, r, 0, Math.PI * 2);
                ctx.shadowColor = 'rgba(186, 230, 253, 0.25)';
                ctx.shadowBlur = 8;
                ctx.fillStyle = g;
                ctx.fill();
                ctx.lineWidth = 0.8;
                ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
                ctx.stroke();

                if (angle !== undefined && r > 4) {
                    ctx.shadowBlur = 0;
                    ctx.rotate(angle);
                    ctx.fillStyle = 'rgba(148, 179, 206, 0.30)';
                    ctx.beginPath();
                    ctx.arc(r * 0.38, -r * 0.12, r * 0.16, 0, Math.PI * 2);
                    ctx.arc(-r * 0.28, r * 0.34, r * 0.13, 0, Math.PI * 2);
                    ctx.arc(-r * 0.32, -r * 0.28, r * 0.10, 0, Math.PI * 2);
                    ctx.fill();
                }

                ctx.restore();
            }

            function drawMiniHat(x, y, S, tilt) {
                ctx.save();
                ctx.translate(x, y);
                ctx.rotate(tilt || -0.1);
                ctx.fillStyle = '#1e293b';
                ctx.beginPath();
                ctx.roundRect(-13 * S, -2.5 * S, 26 * S, 3.6 * S, 2 * S);
                ctx.fill();
                ctx.beginPath();
                ctx.roundRect(-8.2 * S, -14 * S, 16.4 * S, 12.5 * S, 2.5 * S);
                ctx.fill();
                ctx.fillStyle = '#10b981';
                ctx.fillRect(-8.2 * S, -5.4 * S, 16.4 * S, 2.5 * S);
                ctx.restore();
            }

            function drawSnowmanBody(smX, y1, y2, y3, r1, r2, r3, S) {
                if (story.hasB1) drawSnowball(smX, y1, r1, undefined, story.b1Bounce);
                if (story.hasB2) drawSnowball(smX, y2, r2, undefined, story.b2Bounce);
                if (story.hasB3) drawSnowball(smX, y3, r3, undefined, story.b3Bounce);

                if (story.armsProg > 0) {
                    var pa = easeOutBack(clamp(story.armsProg, 0, 1));
                    var idleSway = Math.sin(totalTime * 2.2) * 1.8 * S;
                    ctx.save();
                    ctx.globalAlpha = clamp(story.armsProg * 2, 0, 1);
                    ctx.strokeStyle = '#92400e';
                    ctx.lineWidth = 2.3 * S;
                    ctx.lineCap = 'round';

                    ctx.beginPath();
                    ctx.moveTo(smX - r2 * 0.82, y2 - r2 * 0.1);
                    ctx.lineTo(smX - r2 * 1.78 * pa, y2 - r2 * 0.68 * pa + idleSway);
                    ctx.moveTo(smX - r2 * 1.45 * pa, y2 - r2 * 0.45 * pa + idleSway * 0.7);
                    ctx.lineTo(smX - r2 * 1.66 * pa, y2 - r2 * 0.94 * pa + idleSway);
                    ctx.moveTo(smX + r2 * 0.82, y2 - r2 * 0.1);
                    ctx.lineTo(smX + r2 * 1.78 * pa, y2 - r2 * 0.56 * pa - idleSway * 0.8);
                    ctx.moveTo(smX + r2 * 1.45 * pa, y2 - r2 * 0.40 * pa - idleSway * 0.5);
                    ctx.lineTo(smX + r2 * 1.68 * pa, y2 - r2 * 0.85 * pa - idleSway * 0.8);
                    ctx.stroke();

                    ctx.fillStyle = '#0f172a';
                    for (var b = 0; b < 3; b++) {
                        ctx.beginPath();
                        ctx.arc(smX, y2 - r2 * 0.28 + b * (r2 * 0.36), 1.85 * S * pa, 0, Math.PI * 2);
                        ctx.fill();
                    }
                    ctx.restore();
                }

                if (story.faceProg > 0) {
                    var pf = easeOutBack(clamp(story.faceProg, 0, 1));
                    ctx.save();
                    ctx.globalAlpha = clamp(story.faceProg * 2, 0, 1);

                    var neckY = y2 - r2 * 0.84;
                    ctx.fillStyle = '#10b981';
                    ctx.beginPath();
                    ctx.roundRect(smX - r3 * 0.96 * pf, neckY - 2.5 * S, r3 * 1.92 * pf, 5.2 * S, 3 * S);
                    ctx.fill();
                    ctx.beginPath();
                    ctx.moveTo(smX + r3 * 0.35, neckY + 1.5 * S);
                    ctx.quadraticCurveTo(
                        smX + r3 * 0.75 + Math.sin(totalTime * 2.8) * 1.6,
                        neckY + 7 * S,
                        smX + r3 * 0.52 + Math.sin(totalTime * 2.8) * 2.2,
                        neckY + 13 * S * pf
                    );
                    ctx.lineWidth = 4.2 * S;
                    ctx.lineCap = 'round';
                    ctx.strokeStyle = '#059669';
                    ctx.stroke();

                    ctx.fillStyle = '#0f172a';
                    ctx.beginPath();
                    ctx.arc(smX - r3 * 0.36, y3 - r3 * 0.18, 1.65 * S * pf, 0, Math.PI * 2);
                    ctx.arc(smX + r3 * 0.36, y3 - r3 * 0.18, 1.65 * S * pf, 0, Math.PI * 2);
                    ctx.fill();

                    for (var m = -1.5; m <= 1.5; m += 1) {
                        var ang = Math.PI * 0.5 + m * 0.24;
                        ctx.beginPath();
                        ctx.arc(smX + Math.cos(ang) * r3 * 0.52, y3 + Math.sin(ang) * r3 * 0.45, 0.95 * S * pf, 0, Math.PI * 2);
                        ctx.fill();
                    }

                    ctx.fillStyle = '#fb923c';
                    ctx.beginPath();
                    ctx.moveTo(smX, y3 - 1.2 * S);
                    ctx.lineTo(smX + 9.8 * S * pf, y3 + 1.6 * S);
                    ctx.lineTo(smX, y3 + 2.6 * S);
                    ctx.closePath();
                    ctx.fill();
                    ctx.restore();
                }

                if (story.hatProg > 0) {
                    var ph = clamp(story.hatProg, 0, 1);
                    var dropY = lerp(-44 * S, 0, easeOutBounce(ph));
                    var tilt = lerp(-0.35, -0.1, clamp(ph * 1.4, 0, 1));
                    ctx.save();
                    ctx.globalAlpha = clamp(ph * 3, 0, 1);
                    drawMiniHat(smX, y3 - r3 * 0.84 + dropY, S, tilt);
                    ctx.restore();
                }
            }

            function tick(now) {
                if (!isSnowActive()) return;
                var dt = lastTime ? Math.min(0.05, (now - lastTime) / 1000) : 0.016;
                lastTime = now;
                totalTime += dt;
                frameCount++;

                ctx.clearRect(0, 0, W, H);

                var isMobile = W < 520;
                var S = isMobile ? 0.82 : 1.02;
                var r1 = 22 * S;
                var r2 = 16 * S;
                var r3 = 11.5 * S;

                var smX = isMobile ? Math.max(150, W - 54) : Math.max(220, W - 108);
                var startX = isMobile ? 22 : Math.max(40, smX - 360);

                var driftAtSm = driftAt(smX);
                var groundSm = H - driftAtSm;
                var y1 = groundSm - r1 * 0.62;
                var y2 = y1 - r1 * 0.74 - r2 * 0.68;
                var y3 = y2 - r2 * 0.76 - r3 * 0.68;

                story.b1Bounce *= Math.pow(0.02, dt);
                story.b2Bounce *= Math.pow(0.02, dt);
                story.b3Bounce *= Math.pow(0.02, dt);

                var activeBall = null;

                if (story.phase === 'wait_snow') {
                    if (driftAtSm >= 6) {
                        story.phase = 'roll1';
                        story.t = 0;
                        story.ballAngle = 0;
                        story.prevBallX = startX;
                    }
                } else if (story.phase === 'roll1') {
                    story.t += dt / 3.0;
                    var u1 = clamp(story.t, 0, 1);
                    var bx1 = lerp(startX, smX, 1 - Math.pow(1 - u1, 1.65));
                    var br1 = lerp(3.5 * S, r1, u1);
                    var by1 = H - driftAt(bx1) - br1 * 0.68;
                    story.ballAngle += (bx1 - story.prevBallX) / Math.max(4, br1);
                    story.prevBallX = bx1;
                    if (frameCount % 4 === 0 && u1 < 0.94) {
                        spawnPuff(bx1 - br1 * 0.4, H - driftAt(bx1), 1, 0.7);
                    }
                    activeBall = { x: bx1, y: by1, r: br1, angle: story.ballAngle };
                    if (u1 >= 1) {
                        story.hasB1 = true;
                        story.b1Bounce = 0.7;
                        spawnPuff(smX, groundSm, 8, 1.0);
                        story.phase = 'pause1';
                        story.t = 0;
                    }
                } else if (story.phase === 'pause1') {
                    story.t += dt;
                    if (story.t >= 0.45) {
                        story.phase = 'roll2';
                        story.t = 0;
                        story.ballAngle = 0;
                        story.prevBallX = startX;
                    }
                } else if (story.phase === 'roll2') {
                    story.t += dt / 2.4;
                    var u2 = clamp(story.t, 0, 1);
                    var jumpStart2 = smX - r1 * 2.05;
                    var bx2 = lerp(startX, jumpStart2, easeInOutQuad(u2));
                    var br2 = lerp(3.0 * S, r2, u2);
                    var by2 = H - driftAt(bx2) - br2 * 0.68;
                    story.ballAngle += (bx2 - story.prevBallX) / Math.max(4, br2);
                    story.prevBallX = bx2;
                    if (frameCount % 5 === 0) {
                        spawnPuff(bx2 - br2 * 0.4, H - driftAt(bx2), 1, 0.6);
                    }
                    activeBall = { x: bx2, y: by2, r: br2, angle: story.ballAngle };
                    if (u2 >= 1) {
                        story.phase = 'jump2';
                        story.t = 0;
                        spawnPuff(jumpStart2, H - driftAt(jumpStart2), 6, 0.9);
                    }
                } else if (story.phase === 'jump2') {
                    story.t += dt / 0.78;
                    var uj2 = clamp(story.t, 0, 1);
                    var jumpStart2b = smX - r1 * 2.05;
                    var startY2 = H - driftAt(jumpStart2b) - r2 * 0.68;
                    var jx2 = lerp(jumpStart2b, smX, uj2);
                    var jy2 = lerp(startY2, y2, uj2) - Math.sin(uj2 * Math.PI) * (42 * S);
                    story.ballAngle += dt * 7.0;
                    activeBall = { x: jx2, y: jy2, r: r2, angle: story.ballAngle };
                    if (uj2 >= 1) {
                        story.hasB2 = true;
                        story.b2Bounce = 0.9;
                        story.b1Bounce = 0.45;
                        spawnPuff(smX, y2 + r2 * 0.6, 10, 1.1);
                        story.phase = 'pause2';
                        story.t = 0;
                    }
                } else if (story.phase === 'pause2') {
                    story.t += dt;
                    if (story.t >= 0.45) {
                        story.phase = 'roll3';
                        story.t = 0;
                        story.ballAngle = 0;
                        story.prevBallX = startX;
                    }
                } else if (story.phase === 'roll3') {
                    story.t += dt / 2.1;
                    var u3 = clamp(story.t, 0, 1);
                    var jumpStart3 = smX - r1 * 1.95;
                    var bx3 = lerp(startX, jumpStart3, easeInOutQuad(u3));
                    var br3 = lerp(2.5 * S, r3, u3);
                    var by3 = H - driftAt(bx3) - br3 * 0.68;
                    story.ballAngle += (bx3 - story.prevBallX) / Math.max(3, br3);
                    story.prevBallX = bx3;
                    if (frameCount % 5 === 0) {
                        spawnPuff(bx3 - br3 * 0.4, H - driftAt(bx3), 1, 0.5);
                    }
                    activeBall = { x: bx3, y: by3, r: br3, angle: story.ballAngle };
                    if (u3 >= 1) {
                        story.phase = 'jump3';
                        story.t = 0;
                        spawnPuff(jumpStart3, H - driftAt(jumpStart3), 6, 0.8);
                    }
                } else if (story.phase === 'jump3') {
                    story.t += dt / 0.85;
                    var uj3 = clamp(story.t, 0, 1);
                    var jumpStart3b = smX - r1 * 1.95;
                    var startY3 = H - driftAt(jumpStart3b) - r3 * 0.68;
                    var jx3 = lerp(jumpStart3b, smX, uj3);
                    var jy3 = lerp(startY3, y3, uj3) - Math.sin(uj3 * Math.PI) * (58 * S);
                    story.ballAngle += dt * 8.5;
                    activeBall = { x: jx3, y: jy3, r: r3, angle: story.ballAngle };
                    if (uj3 >= 1) {
                        story.hasB3 = true;
                        story.b3Bounce = 0.95;
                        story.b2Bounce = 0.45;
                        spawnPuff(smX, y3 + r3 * 0.6, 10, 1.1);
                        story.phase = 'pause3';
                        story.t = 0;
                    }
                } else if (story.phase === 'pause3') {
                    story.t += dt;
                    if (story.t >= 0.45) {
                        story.phase = 'decor_arms';
                        story.t = 0;
                        spawnPuff(smX, y2, 7, 0.9);
                    }
                } else if (story.phase === 'decor_arms') {
                    story.armsProg = Math.min(1, story.armsProg + dt / 0.55);
                    if (story.armsProg >= 1) {
                        story.t += dt;
                        if (story.t >= 0.25) {
                            story.phase = 'decor_face';
                            story.t = 0;
                            spawnPuff(smX, y3, 7, 0.9);
                        }
                    }
                } else if (story.phase === 'decor_face') {
                    story.faceProg = Math.min(1, story.faceProg + dt / 0.55);
                    if (story.faceProg >= 1) {
                        story.t += dt;
                        if (story.t >= 0.25) {
                            story.phase = 'decor_hat';
                            story.t = 0;
                        }
                    }
                } else if (story.phase === 'decor_hat') {
                    story.hatProg = Math.min(1, story.hatProg + dt / 0.78);
                    if (story.hatProg >= 0.42 && !story.hatLanded) {
                        story.hatLanded = true;
                        story.b3Bounce = 0.45;
                        spawnPuff(smX, y3 - r3 * 0.9, 8, 1.0);
                    }
                    if (story.hatProg >= 1) {
                        story.phase = 'done';
                    }
                }

                var visibleCards = getVisibleCards(now, isMobile);

                drawSnowmanBody(smX, y1, y2, y3, r1, r2, r3, S);
                if (activeBall) {
                    drawSnowball(activeBall.x, activeBall.y, activeBall.r, activeBall.angle, 0);
                }

                var depositScale = isMobile ? 0.85 : 0.65;
                for (var i = 0; i < flakes.length; i++) {
                    var fl = flakes[i];
                    var prevY = fl.y;
                    fl.y += fl.vy * dt;
                    fl.x += (Math.sin(totalTime * fl.swaySpeed + fl.phase) * fl.swayAmp + fl.vx) * dt;

                    if (fl.x > W + 6) fl.x = -6;
                    if (fl.x < -6) fl.x = W + 6;

                    var landedOnCard = false;
                    if (fl.canLandCard && visibleCards.length > 0) {
                        for (var ci = 0; ci < visibleCards.length; ci++) {
                            var card = visibleCards[ci];
                            if (fl.x >= card.leftX && fl.x <= card.rightX) {
                                var surfY = card.topY - card.state.maxVal * 0.55;
                                if (prevY + fl.r <= card.topY + 2 && fl.y + fl.r >= surfY) {
                                    if (depositOnCard(card, fl.x, fl.r)) {
                                        flakes[i] = makeFlake(false);
                                        landedOnCard = true;
                                        break;
                                    }
                                }
                            }
                        }
                    }
                    if (landedOnCard) continue;

                    var idx = clamp(Math.round(fl.x / STEP), 0, cols - 1);
                    var groundY = H - heights[idx];

                    if (fl.y + fl.r >= groundY) {
                        var deposit = fl.r * depositScale;
                        for (var k = -4; k <= 4; k++) {
                            var ni = idx + k;
                            if (ni >= 0 && ni < cols) {
                                var weight = Math.exp(-(k * k) / 5.5);
                                heights[ni] = Math.min(MAX_H, heights[ni] + deposit * weight);
                            }
                        }
                        flakes[i] = makeFlake(false);
                        continue;
                    }

                    ctx.beginPath();
                    ctx.arc(fl.x, fl.y, fl.r, 0, Math.PI * 2);
                    ctx.fillStyle = 'rgba(241, 245, 249, ' + fl.alpha.toFixed(2) + ')';
                    ctx.fill();
                }

                smoothAndDrawCardSnow(visibleCards);

                for (var p = puffs.length - 1; p >= 0; p--) {
                    var pf = puffs[p];
                    pf.x += pf.vx;
                    pf.y += pf.vy;
                    pf.vy += 0.04;
                    pf.life -= dt * 1.9;
                    if (pf.life <= 0) {
                        puffs.splice(p, 1);
                        continue;
                    }
                    ctx.beginPath();
                    ctx.arc(pf.x, pf.y, pf.r, 0, Math.PI * 2);
                    ctx.fillStyle = 'rgba(226, 242, 255, ' + (pf.life * 0.85).toFixed(2) + ')';
                    ctx.fill();
                }

                if (frameCount % 8 === 0) {
                    smoothHeights();
                }

                ctx.save();
                ctx.beginPath();
                ctx.moveTo(0, H);
                ctx.lineTo(0, H - heights[0]);
                for (var j = 0; j < cols - 1; j++) {
                    var x1 = j * STEP;
                    var yd1 = H - heights[j];
                    var x2 = (j + 1) * STEP;
                    var yd2 = H - heights[j + 1];
                    ctx.quadraticCurveTo(x1, yd1, (x1 + x2) / 2, (yd1 + yd2) / 2);
                }
                ctx.lineTo(W, H);
                ctx.closePath();

                var grad = ctx.createLinearGradient(0, H - MAX_H, 0, H);
                grad.addColorStop(0, 'rgba(248, 250, 252, 0.94)');
                grad.addColorStop(0.55, 'rgba(226, 232, 240, 0.88)');
                grad.addColorStop(1, 'rgba(186, 230, 253, 0.80)');
                ctx.shadowColor = 'rgba(186, 230, 253, 0.35)';
                ctx.shadowBlur = 10;
                ctx.fillStyle = grad;
                ctx.fill();
                ctx.restore();

                rafId = requestAnimationFrame(tick);
            }

            function applyState() {
                var active = isSnowActive();
                btn.style.display = (currentMode === 'login') ? 'none' : 'inline-flex';

                if (userPref) {
                    btn.classList.add('active');
                } else {
                    btn.classList.remove('active');
                }

                if (active) {
                    canvas.style.opacity = '1';
                    resize();
                    if (!rafId) {
                        lastTime = 0;
                        rafId = requestAnimationFrame(tick);
                    }
                } else {
                    canvas.style.opacity = '0';
                    setTimeout(function() {
                        if (!isSnowActive()) {
                            if (rafId) {
                                cancelAnimationFrame(rafId);
                                rafId = null;
                            }
                            ctx.clearRect(0, 0, W, H);
                            heights.fill(0);
                            cardSnowMap = new WeakMap();
                            puffs = [];
                            resetStory();
                        }
                    }, 460);
                }
            }

            window.__setSnowMode = function(m) {
                currentMode = m;
                trackedCards = [];
                lastCardScan = 0;
                if (m === 'login') {
                    canvas.classList.add('snow-behind');
                } else {
                    canvas.classList.remove('snow-behind');
                }
                applyState();
            };

            btn.addEventListener('click', function() {
                userPref = !userPref;
                try {
                    localStorage.setItem(prefKey, userPref ? '1' : '0');
                } catch (e) {}
                applyState();
            });

            window.__stopMieszkanieSnow = function() {
                stopped = true;
                if (rafId) cancelAnimationFrame(rafId);
                window.removeEventListener('resize', resize);
                if (window.visualViewport) {
                    window.visualViewport.removeEventListener('resize', resize);
                }
            };

            window.__setSnowMode(currentMode);
        })();
        `;
        parentDoc.body.appendChild(script);
    })();
    </script>
    """.replace("__GSAP_BLOCK__", gsap_block)
        .replace("__SNOW_MODE__", mode)
        .replace("__IS_WINTER__", "true" if is_winter else "false")
    )
    components.html(html_code, height=0)


# 4. Nowoczesny CSS
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

html, body {
    background-color: #070b14 !important;
    background-image:
        radial-gradient(at 15% 0%, rgba(16, 185, 129, 0.12) 0px, transparent 48%),
        radial-gradient(at 85% 5%, rgba(56, 189, 248, 0.10) 0px, transparent 48%),
        radial-gradient(at 50% 100%, rgba(16, 185, 129, 0.05) 0px, transparent 50%) !important;
    background-attachment: fixed !important;
    color: #f8fafc !important;
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main {
    background: transparent !important;
    color: #f8fafc !important;
}

[data-testid="stHeader"] {
    background: rgba(7, 11, 20, 0.6) !important;
    backdrop-filter: blur(10px);
}

.block-container {
    padding-top: 3.4rem !important;
    padding-bottom: 3rem !important;
    max-width: 760px;
}

@keyframes fadeSlideUp {
    0% { opacity: 0; transform: translateY(14px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes float-up {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-2.5px); }
}

@keyframes float-down {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(2.5px); }
}

@keyframes pulse-dot {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

@keyframes pulse-dot-red {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 7px rgba(239, 68, 68, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
}

@keyframes pulse-dot-amber {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 7px rgba(245, 158, 11, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
}

@keyframes shimmerSweep {
    0% { transform: translateX(-120%) skewX(-20deg); }
    100% { transform: translateX(220%) skewX(-20deg); }
}

@keyframes growBar {
    0% { width: 0%; }
}

.header-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 6px;
}

.header-title {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-size: 1.55rem;
    font-weight: 800;
    color: #f8fafc;
    margin: 0;
    line-height: 1.2;
    letter-spacing: -0.03em;
}

.admin-badge {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #38bdf8;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.28);
    padding: 3px 9px;
    border-radius: 6px;
    margin-top: 4px;
}

.section-header {
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 1.05rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 18px 0 12px 0;
    letter-spacing: -0.01em;
}

.status-pill-rented {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background-color: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.4);
    color: #34d399;
    font-size: 0.76rem;
    font-weight: 700;
    padding: 4px 11px;
    border-radius: 999px;
}

.status-pill-empty {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background-color: rgba(239, 68, 68, 0.12);
    border: 1px solid rgba(239, 68, 68, 0.4);
    color: #f87171;
    font-size: 0.76rem;
    font-weight: 700;
    padding: 4px 11px;
    border-radius: 999px;
}

.status-pill-amber {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background-color: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.45);
    color: #fbbf24;
    font-size: 0.76rem;
    font-weight: 700;
    padding: 4px 11px;
    border-radius: 999px;
}

.dot-green {
    width: 8px; height: 8px;
    background-color: #10b981;
    border-radius: 50%;
    display: inline-block;
    animation: pulse-dot 2s infinite;
}

.dot-red {
    width: 8px; height: 8px;
    background-color: #ef4444;
    border-radius: 50%;
    display: inline-block;
    animation: pulse-dot-red 2s infinite;
}

.dot-amber {
    width: 8px; height: 8px;
    background-color: #f59e0b;
    border-radius: 50%;
    display: inline-block;
    animation: pulse-dot-amber 2s infinite;
}

.hero-card {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.14) 0%, rgba(15, 23, 42, 0.92) 55%, rgba(56, 189, 248, 0.12) 100%);
    border: 1px solid rgba(52, 211, 153, 0.28);
    border-radius: 18px;
    padding: 22px 24px;
    margin-bottom: 16px;
    box-shadow: 0 14px 36px -10px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    animation: fadeSlideUp 0.45s ease-out both;
}

.hero-card::after {
    content: "";
    position: absolute;
    top: 0; left: 0;
    width: 45%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.05), transparent);
    animation: shimmerSweep 6s infinite ease-in-out;
    pointer-events: none;
}

.hero-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 12px;
}

.hero-label {
    color: #94a3b8;
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 6px;
}

.hero-big-val {
    color: #ffffff;
    font-size: clamp(1.9rem, 5vw, 2.45rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.1;
}

.hero-sub-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(15, 23, 42, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #cbd5e1;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 10px;
}

.prog-wrap {
    margin-top: 18px;
    padding-top: 14px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.prog-head {
    display: flex;
    justify-content: space-between;
    font-size: 0.78rem;
    color: #cbd5e1;
    font-weight: 600;
    margin-bottom: 7px;
    flex-wrap: wrap;
    gap: 6px;
}

.prog-track {
    width: 100%;
    height: 9px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
}

.prog-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #10b981 0%, #38bdf8 100%);
    box-shadow: 0 0 12px rgba(16, 185, 129, 0.5);
    animation: growBar 1.2s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.prog-fill-purple {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #8b5cf6 0%, #38bdf8 100%);
    box-shadow: 0 0 12px rgba(139, 92, 246, 0.45);
    animation: growBar 1.2s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.fin-card {
    position: relative;
    background: linear-gradient(155deg, rgba(30, 41, 59, 0.78) 0%, rgba(15, 23, 42, 0.92) 100%);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 10px;
    box-shadow: 0 10px 25px -8px rgba(0, 0, 0, 0.45);
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.25s ease, box-shadow 0.25s ease;
    animation: fadeSlideUp 0.5s ease-out both;
    overflow: hidden;
}

.fin-card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent, rgba(255,255,255,0.12));
    opacity: 0.85;
}

.fin-card:hover {
    border-color: rgba(255, 255, 255, 0.22);
    transform: translateY(-3px);
    box-shadow: 0 16px 32px -10px rgba(0, 0, 0, 0.6);
}

.card-warn { border-color: rgba(245, 158, 11, 0.45) !important; }
.card-danger { border-color: rgba(239, 68, 68, 0.5) !important; }

.accent-emerald { --accent: linear-gradient(90deg, #10b981, #34d399); }
.accent-sky { --accent: linear-gradient(90deg, #0ea5e9, #38bdf8); }
.accent-amber { --accent: linear-gradient(90deg, #f59e0b, #fbbf24); }
.accent-rose { --accent: linear-gradient(90deg, #ef4444, #fb7185); }
.accent-purple { --accent: linear-gradient(90deg, #8b5cf6, #c084fc); }

.fin-title {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #94a3b8;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-bottom: 7px;
}

.fin-value {
    color: #f8fafc;
    font-size: clamp(1.42rem, 3.8vw, 1.75rem);
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.02em;
    margin-bottom: 13px;
}

.fin-badge-green {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background-color: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.32);
    color: #34d399;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 7px;
}

.fin-badge-red {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background-color: rgba(239, 68, 68, 0.14);
    border: 1px solid rgba(239, 68, 68, 0.38);
    color: #f87171;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 7px;
}

.fin-badge-amber {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background-color: rgba(245, 158, 11, 0.15);
    border: 1px solid rgba(245, 158, 11, 0.4);
    color: #fbbf24;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 7px;
}

.fin-badge-sky {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background-color: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.35);
    color: #38bdf8;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 7px;
}

.fin-arrow-up {
    display: inline-flex;
    align-items: center;
    animation: float-up 1.5s infinite ease-in-out;
}

.fin-arrow-down {
    display: inline-flex;
    align-items: center;
    animation: float-down 1.5s infinite ease-in-out;
}

.fin-date {
    display: flex;
    align-items: center;
    color: #64748b;
    font-size: 0.72rem;
    margin-top: 9px;
}

.activity-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    background: rgba(30, 41, 59, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 11px 15px;
    margin-bottom: 6px;
}

.activity-note {
    color: #f1f5f9;
    font-size: 0.88rem;
    font-weight: 600;
}

.activity-meta {
    color: #64748b;
    font-size: 0.75rem;
    margin-top: 2px;
}

.activity-amount {
    color: #34d399;
    font-weight: 800;
    font-size: 0.95rem;
    white-space: nowrap;
}

.prio-tag {
    display: inline-flex;
    align-items: center;
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 3px 8px;
    border-radius: 6px;
    margin-right: 6px;
}
.prio-high { background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.35); }
.prio-med { background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.35); }
.prio-low { background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.35); }

.status-tag {
    display: inline-flex;
    align-items: center;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 6px;
    float: right;
}
.st-todo { background: rgba(148, 163, 184, 0.14); color: #cbd5e1; }
.st-wip { background: rgba(56, 189, 248, 0.15); color: #38bdf8; }
.st-done { background: rgba(16, 185, 129, 0.15); color: #34d399; }

div.stButton > button, div[data-testid="stPopover"] > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stExpander"] {
    background: rgba(15, 23, 42, 0.55) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
}

hr {
    border-color: rgba(255, 255, 255, 0.07) !important;
    margin: 1.4rem 0 !important;
}
</style>
""",
    unsafe_allow_html=True,
)


# 5. Połączenie z Supabase + jednorazowe migracje (@st.cache_resource) + cache odczytów (@st.cache_data)
@st.cache_resource
def get_engine():
    return create_engine(st.secrets["DATABASE_URL"], pool_pre_ping=True)


@st.cache_resource
def init_db_schema(_engine):
    with _engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS total_renovations NUMERIC(10, 2) DEFAULT 0;"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS is_rented BOOLEAN DEFAULT TRUE;"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS earned_interest NUMERIC(10, 2) DEFAULT 0;"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS savings_goal NUMERIC(10, 2) DEFAULT 50000;"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS rent_paid_month TEXT DEFAULT '';"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS rent_due_day INTEGER DEFAULT 10;"
            )
        )
        conn.execute(
            text("ALTER TABLE settings ADD COLUMN IF NOT EXISTS lease_end_date DATE;")
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS deposit_amount NUMERIC(10, 2) DEFAULT 0;"
            )
        )
        conn.execute(
            text(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS insurance_end_date DATE;"
            )
        )
        conn.execute(text("""
                CREATE TABLE IF NOT EXISTS income_history (
                    id BIGSERIAL PRIMARY KEY,
                    payment_date DATE NOT NULL,
                    amount NUMERIC(10, 2) NOT NULL,
                    tax_amount NUMERIC(10, 2) DEFAULT 0,
                    savings_amount NUMERIC(10, 2) DEFAULT 0,
                    note TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
                """))
        conn.execute(
            text(
                "ALTER TABLE income_history ADD COLUMN IF NOT EXISTS savings_amount NUMERIC(10, 2) DEFAULT 0;"
            )
        )
    return True


engine = get_engine()
init_db_schema(engine)


@st.cache_data(ttl=60, show_spinner=False)
def load_dashboard_data():
    with engine.connect() as conn:
        row = (
            conn.execute(text("SELECT * FROM settings WHERE id = 1"))
            .mappings()
            .fetchone()
        )
        settings_dict = dict(row) if row else {}
        tasks = pd.read_sql(
            text(
                "SELECT id, title, priority, status, estimated_cost, assigned_to FROM"
                " renovations ORDER BY CASE WHEN status='Do zrobienia' THEN 1 WHEN"
                " status='W trakcie' THEN 2 ELSE 3 END, id DESC"
            ),
            conn,
        )
        meters = pd.read_sql(
            text(
                "SELECT id, reading_date, meter_type, value, note FROM meters ORDER"
                " BY reading_date DESC, id DESC"
            ),
            conn,
        )
        history = pd.read_sql(
            text(
                "SELECT id, payment_date, amount, tax_amount, COALESCE(savings_amount, 0) AS savings_amount, note"
                " FROM income_history ORDER BY payment_date DESC, id DESC LIMIT 10"
            ),
            conn,
        )
    return settings_dict, tasks, meters, history


def clear_data_cache():
    load_dashboard_data.clear()


# 6. Obsługa ciasteczek (zapamiętywanie logowania na 30 dni) i sesji
cookie_manager = stx.CookieManager(key="mieszkanie_cookies")

valid_user_viewer = str(st.secrets.get("USER_RODZINA", "rodzina")).strip().lower()
valid_user_admin = str(st.secrets.get("USER_ADMIN", "admin")).strip().lower()

token_viewer = hashlib.sha256(
    f"{valid_user_viewer}_{st.secrets['PASS_RODZINA']}".encode()
).hexdigest()
token_admin = hashlib.sha256(
    f"{valid_user_admin}_{st.secrets['PASS_ADMIN']}".encode()
).hexdigest()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.user_name = None

if "logout_clicked" not in st.session_state:
    st.session_state.logout_clicked = False

if "page" not in st.session_state:
    st.session_state.page = "dashboard"

saved_token = cookie_manager.get(cookie="auth_token")
if (
    not st.session_state.logged_in
    and not st.session_state.logout_clicked
    and saved_token
):
    if saved_token == token_admin:
        st.session_state.logged_in = True
        st.session_state.role = "admin"
        st.session_state.user_name = "Administrator"
    elif saved_token == token_viewer:
        st.session_state.logged_in = True
        st.session_state.role = "viewer"
        st.session_state.user_name = "Rodzina"

# =========================================================
# EKRAN LOGOWANIA (SZKLANA KARTA + ŚNIEG ZA KARTĄ W SEZONIE)
# =========================================================
if not st.session_state.logged_in:
    st.markdown(
        """
<style>
[data-testid="stHeader"] {
    background: transparent !important;
    backdrop-filter: none !important;
}

.block-container, [data-testid="stMainBlockContainer"] {
    position: relative !important;
    z-index: 5 !important;
    max-width: 440px !important;
    padding-top: clamp(2.8rem, 9vh, 6rem) !important;
    padding-bottom: 5rem !important;
}

@keyframes loginCardIn {
    0% { opacity: 0; transform: translateY(24px) scale(0.97); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes logoFloat {
    0%, 100% { transform: translateY(0px); box-shadow: 0 0 28px rgba(16, 185, 129, 0.28), inset 0 1px 0 rgba(255,255,255,0.22); }
    50% { transform: translateY(-5px); box-shadow: 0 8px 36px rgba(56, 189, 248, 0.36), inset 0 1px 0 rgba(255,255,255,0.3); }
}

@keyframes titleShine {
    0% { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

@keyframes borderBeam {
    0%, 100% { opacity: 0.65; transform: scaleX(0.85); }
    50% { opacity: 1; transform: scaleX(1); }
}

[data-testid="stForm"] {
    position: relative !important;
    z-index: 10 !important;
    background: linear-gradient(155deg, rgba(15, 23, 42, 0.66) 0%, rgba(9, 14, 28, 0.78) 100%) !important;
    backdrop-filter: blur(18px) saturate(155%) !important;
    -webkit-backdrop-filter: blur(18px) saturate(155%) !important;
    border: 1px solid rgba(255, 255, 255, 0.13) !important;
    border-radius: 24px !important;
    padding: 32px 28px 26px 28px !important;
    box-shadow:
        0 28px 65px -16px rgba(0, 0, 0, 0.8),
        0 0 46px -12px rgba(16, 185, 129, 0.22),
        inset 0 1px 0 rgba(255, 255, 255, 0.16) !important;
    animation: loginCardIn 0.75s cubic-bezier(0.22, 1, 0.36, 1) both;
    overflow: hidden;
}

[data-testid="stForm"]::before {
    content: "";
    position: absolute;
    top: 0; left: 10%; right: 10%;
    height: 2px;
    background: linear-gradient(90deg, transparent, #10b981, #38bdf8, transparent);
    animation: borderBeam 4s ease-in-out infinite;
}

.login-emblem-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin-bottom: 18px;
}

.login-emblem {
    width: 62px;
    height: 62px;
    border-radius: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(145deg, rgba(16, 185, 129, 0.22), rgba(14, 165, 233, 0.18));
    border: 1px solid rgba(52, 211, 153, 0.42);
    margin-bottom: 14px;
    animation: logoFloat 3.6s ease-in-out infinite;
}

.login-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #34d399;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 4px 11px;
    border-radius: 999px;
    margin-bottom: 10px;
}

.login-title {
    font-size: 1.72rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin: 0 0 4px 0;
    background: linear-gradient(90deg, #ffffff 0%, #bae6fd 35%, #6ee7b7 65%, #ffffff 100%);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: titleShine 6s linear infinite;
}

.login-sub {
    color: #94a3b8;
    font-size: 0.85rem;
    margin: 0;
}

[data-testid="stForm"] [data-baseweb="base-input"] {
    background: rgba(7, 11, 20, 0.62) !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 12px !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease, background 0.25s ease !important;
}

[data-testid="stForm"] [data-baseweb="base-input"]:focus-within {
    background: rgba(7, 11, 20, 0.86) !important;
    border-color: #10b981 !important;
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.22) !important;
}

[data-testid="stForm"] [data-baseweb="base-input"] input {
    background: transparent !important;
    color: #f8fafc !important;
}

[data-testid="stForm"] label p {
    color: #cbd5e1 !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
}

[data-testid="stFormSubmitButton"] button {
    margin-top: 8px !important;
    height: 46px !important;
    border: none !important;
    border-radius: 13px !important;
    background: linear-gradient(135deg, #10b981 0%, #0ea5e9 100%) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    font-size: 0.94rem !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 12px 28px -8px rgba(16, 185, 129, 0.55) !important;
    transition: transform 0.22s ease, box-shadow 0.22s ease, filter 0.22s ease !important;
}

[data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 18px 34px -8px rgba(56, 189, 248, 0.55) !important;
    filter: brightness(1.07) !important;
}

[data-testid="stFormSubmitButton"] button:active {
    transform: translateY(0px) !important;
}

.login-footer {
    position: relative;
    z-index: 10;
    text-align: center;
    color: #64748b;
    font-size: 0.74rem;
    margin-top: 14px;
    letter-spacing: 0.02em;
    animation: fadeSlideUp 0.9s ease both;
}
</style>
""",
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
        st.markdown(
            f'<div class="login-emblem-wrap">'
            f'<div class="login-emblem">{SVG_HOME_LG}</div>'
            f'<div class="login-pill">{SVG_LOCK_SM} Panel inwestycji · Dostęp chroniony</div>'
            f'<h2 class="login-title">Mieszkanie Babci</h2>'
            f'<p class="login-sub">Wpisz swoje dane, aby otworzyć podsumowanie</p>'
            f"</div>",
            unsafe_allow_html=True,
        )
        user = st.text_input("Login").strip().lower()
        pwd = st.text_input("Hasło", type="password")
        remember = st.checkbox("Zapamiętaj mnie na tym urządzeniu (30 dni)", value=True)

        if st.form_submit_button(
            "Zaloguj się",
            icon=":material/login:",
            use_container_width=True,
            type="primary",
        ):
            if user == valid_user_viewer and pwd == st.secrets["PASS_RODZINA"]:
                st.session_state.logged_in = True
                st.session_state.logout_clicked = False
                st.session_state.role = "viewer"
                st.session_state.user_name = "Rodzina"
                if remember:
                    cookie_manager.set(
                        "auth_token",
                        token_viewer,
                        expires_at=datetime.now() + timedelta(days=30),
                    )
                    time.sleep(0.3)
                st.rerun()
            elif user == valid_user_admin and pwd == st.secrets["PASS_ADMIN"]:
                st.session_state.logged_in = True
                st.session_state.logout_clicked = False
                st.session_state.role = "admin"
                st.session_state.user_name = "Administrator"
                if remember:
                    cookie_manager.set(
                        "auth_token",
                        token_admin,
                        expires_at=datetime.now() + timedelta(days=30),
                    )
                    time.sleep(0.3)
                st.rerun()
            else:
                st.error("Nieprawidłowy login lub hasło.")

    st.markdown(
        '<div class="login-footer">Połączenie szyfrowane · Panel rodzinny</div>',
        unsafe_allow_html=True,
    )

    render_snow_and_animations(mode="login", run_gsap=False, is_winter=IS_WINTER)
    st.stop()

is_admin = st.session_state.role == "admin"

# --- POBRANIE DANYCH Z BAZY (Z CACHE) ---
s, df_tasks, df_meters, df_history = load_dashboard_data()


def get_val(key, default=0.0):
    return float(s[key]) if s and s.get(key) is not None else default


def get_int(key, default=10):
    return int(s[key]) if s and s.get(key) is not None else default


def get_dt(key):
    return (
        s[key].strftime("%d.%m.%Y %H:%M")
        if s and s.get(key) is not None
        else "Brak zmian"
    )


def get_date(key):
    val = s.get(key) if s else None
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.date()
    return val


today = date.today()
current_ym = today.strftime("%Y-%m")
current_month_pl = POLISH_MONTHS[today.month]

is_rented = bool(s["is_rented"]) if s and s.get("is_rented") is not None else True
rent_paid_month = str(s["rent_paid_month"]) if s and s.get("rent_paid_month") else ""
rent_due_day = get_int("rent_due_day", 10)
is_paid_this_month = rent_paid_month == current_ym

lease_end_date = get_date("lease_end_date")
deposit_amount = get_val("deposit_amount", 0.0)
insurance_end_date = get_date("insurance_end_date")

# --- GÓRNY PASEK ---
top1, top2 = st.columns([3, 1])
with top1:
    if is_rented:
        rent_badge = '<span class="status-pill-rented"><span class="dot-green"></span>Wynajmowane</span>'
        if is_paid_this_month:
            pay_badge = f'<span class="status-pill-rented">{SVG_CHECK_SM} {current_month_pl}: Opłacone</span>'
        elif today.day <= rent_due_day:
            pay_badge = f'<span class="status-pill-amber"><span class="dot-amber"></span>{current_month_pl}: Do {rent_due_day}. dnia</span>'
        else:
            pay_badge = f'<span class="status-pill-empty"><span class="dot-red"></span>{current_month_pl}: Po terminie (do {rent_due_day}.)</span>'
    else:
        rent_badge = '<span class="status-pill-empty"><span class="dot-red"></span>Niewynajmowane</span>'
        pay_badge = ""

    admin_tag_html = (
        '<div class="admin-badge">Tryb: Administrator</div>' if is_admin else ""
    )

    st.markdown(
        f'<div class="header-wrap"><span class="header-title">{SVG_HOME} Mieszkanie Babci</span>{rent_badge}{pay_badge}</div>{admin_tag_html}',
        unsafe_allow_html=True,
    )

with top2:
    if st.button("Wyloguj", icon=":material/logout:", use_container_width=True):
        try:
            cookie_manager.delete("auth_token")
        except Exception:
            pass
        st.session_state.logged_in = False
        st.session_state.logout_clicked = True
        time.sleep(0.3)
        st.rerun()

# Pasek nawigacji
if is_admin:
    nav1, nav2, nav3 = st.columns([2, 2, 1.4])
    with nav1:
        if st.button(
            "Panel główny",
            icon=":material/dashboard:",
            use_container_width=True,
            type="primary" if st.session_state.page == "dashboard" else "secondary",
        ):
            st.session_state.page = "dashboard"
            st.rerun()
    with nav2:
        if st.button(
            "Oszczędności (2030/35)",
            icon=":material/trending_up:",
            use_container_width=True,
            type="primary" if st.session_state.page == "compound" else "secondary",
        ):
            st.session_state.page = "compound"
            st.rerun()
    with nav3:
        toggle_label = "Ustaw: Wolne" if is_rented else "Wynajmowane"
        if st.button(toggle_label, icon=":material/sync:", use_container_width=True):
            with engine.begin() as conn:
                conn.execute(
                    text("UPDATE settings SET is_rented = :r WHERE id = 1"),
                    {"r": not is_rented},
                )
            clear_data_cache()
            st.rerun()
else:
    nav1, nav2 = st.columns(2)
    with nav1:
        if st.button(
            "Panel główny",
            icon=":material/dashboard:",
            use_container_width=True,
            type="primary" if st.session_state.page == "dashboard" else "secondary",
        ):
            st.session_state.page = "dashboard"
            st.rerun()
    with nav2:
        if st.button(
            "Oszczędności i Prognoza",
            icon=":material/trending_up:",
            use_container_width=True,
            type="primary" if st.session_state.page == "compound" else "secondary",
        ):
            st.session_state.page = "compound"
            st.rerun()

# Konfiguracja 5 kafelków finansowych
TILES = [
    {
        "key": "income",
        "title": "Przychód bez podatku",
        "col_val": "total_rent_income",
        "col_last": "last_income_netto",
        "col_date": "last_income_date",
        "val": get_val("total_rent_income"),
        "last": get_val("last_income_netto"),
        "date": get_dt("last_income_date"),
        "is_expense": False,
        "accent": "accent-emerald",
    },
    {
        "key": "tax",
        "title": "Podatek",
        "col_val": "total_tax_paid",
        "col_last": "last_tax",
        "col_date": "last_tax_date",
        "val": get_val("total_tax_paid"),
        "last": get_val("last_tax"),
        "date": get_dt("last_tax_date"),
        "is_expense": False,
        "accent": "accent-amber",
    },
    {
        "key": "savings",
        "title": "Konto oszczędnościowe",
        "col_val": "total_savings",
        "col_last": "last_savings_add",
        "col_date": "last_savings_date",
        "val": get_val("total_savings"),
        "last": get_val("last_savings_add"),
        "date": get_dt("last_savings_date"),
        "is_expense": False,
        "accent": "accent-sky",
    },
    {
        "key": "renovations",
        "title": "Wydane na remonty",
        "col_val": "total_renovations",
        "col_last": "last_renovation_add",
        "col_date": "last_renovation_date",
        "val": get_val("total_renovations"),
        "last": get_val("last_renovation_add"),
        "date": get_dt("last_renovation_date"),
        "is_expense": True,
        "accent": "accent-rose",
    },
    {
        "key": "other",
        "title": "Inne",
        "col_val": "other_funds",
        "col_last": "last_other_add",
        "col_date": "last_other_date",
        "val": get_val("other_funds"),
        "last": get_val("last_other_add"),
        "date": get_dt("last_other_date"),
        "is_expense": True,
        "accent": "accent-purple",
    },
]


def render_tile(tile, delay_idx=0):
    val_str = fmt_zl(tile["val"], 2)
    last_str = fmt_zl(tile["last"], 2)

    if tile["is_expense"]:
        badge_class = "fin-badge-red"
        arrow_html = f'<span class="fin-arrow-down">{SVG_ARROW_DOWN}</span>'
        label_prefix = "Ostatni wydatek: -"
    else:
        badge_class = "fin-badge-green"
        arrow_html = f'<span class="fin-arrow-up">{SVG_ARROW_UP}</span>'
        label_prefix = "Ostatnia wpłata: +"

    delay_css = f"animation-delay: {delay_idx * 0.06:.2f}s;"
    html = (
        f'<div class="fin-card {tile["accent"]}" style="{delay_css}">'
        f'<div class="fin-title">{tile["title"]}</div>'
        f'<div class="fin-value"><span class="gsap-counter" data-target="{tile["val"]:.2f}" data-decimals="2" data-suffix=" zł">{val_str}</span></div>'
        f'<div class="{badge_class}">{arrow_html} {label_prefix}{last_str}</div>'
        f'<div class="fin-date">{SVG_CLOCK} Modyfikacja: {tile["date"]}</div>'
        f"</div>"
    )
    st.markdown(html, unsafe_allow_html=True)

    if is_admin:
        with st.popover(
            f"Edytuj: {tile['title']}", icon=":material/edit:", use_container_width=True
        ):
            mode = st.radio(
                "Tryb zmiany:",
                ["Dodaj kwotę do obecnej wartości", "Ustaw nową kwotę całkowitą"],
                key=f"m_{tile['key']}",
            )
            amount = st.number_input(
                "Kwota (zł)",
                min_value=0.0,
                value=100.0,
                step=50.0,
                key=f"a_{tile['key']}",
            )
            if st.button(
                "Zapisz zmiany",
                icon=":material/check:",
                key=f"b_{tile['key']}",
                use_container_width=True,
                type="primary",
            ):
                new_total = (tile["val"] + amount) if "Dodaj" in mode else amount
                now_ts = datetime.now()
                with engine.begin() as conn:
                    q = text(
                        f"UPDATE settings SET {tile['col_val']} = :v, {tile['col_last']}"
                        f" = :l, {tile['col_date']} = :d WHERE id = 1"
                    )
                    conn.execute(q, {"v": new_total, "l": amount, "d": now_ts})
                clear_data_cache()
                st.rerun()


def format_priority_badge(prio_raw):
    p = str(prio_raw).lower()
    if "pilne" in p or "1" in p:
        return '<span class="prio-tag prio-high">Pilne</span>'
    elif "standard" in p:
        return '<span class="prio-tag prio-med">Standard</span>'
    return '<span class="prio-tag prio-low">Drobiazg</span>'


def format_status_badge(status_raw):
    if status_raw == "Zrobione":
        return '<span class="status-tag st-done">Zrobione</span>'
    elif status_raw == "W trakcie":
        return '<span class="status-tag st-wip">W trakcie</span>'
    return '<span class="status-tag st-todo">Do zrobienia</span>'


# =========================================================
# WIDOK 1: PANEL GŁÓWNY
# =========================================================
if st.session_state.page == "dashboard":
    v_income = TILES[0]["val"]
    v_tax = TILES[1]["val"]
    v_savings = TILES[2]["val"]
    v_renov = TILES[3]["val"]
    v_other = TILES[4]["val"]
    savings_goal = max(1.0, get_val("savings_goal", 50000.0))

    total_costs = v_tax + v_renov + v_other
    net_balance = v_income - v_renov - v_other
    goal_pct = min(100.0, (v_savings / savings_goal) * 100.0)

    hero_html = (
        f'<div class="hero-card">'
        f'<div class="hero-top">'
        f"<div>"
        f'<div class="hero-label">Bilans Mieszkania (Przychód netto - Wydatki)</div>'
        f'<div class="hero-big-val"><span class="gsap-counter" data-target="{net_balance:.2f}" data-decimals="2" data-suffix=" zł">{fmt_zl(net_balance, 2)}</span></div>'
        f"</div>"
        f'<div class="hero-sub-pill">Łączne koszty: {fmt_zl(total_costs, 0)}</div>'
        f"</div>"
        f'<div class="prog-wrap">'
        f'<div class="prog-head">'
        f"<span>Cel oszczędnościowy: {fmt_zl(v_savings, 0)} / {fmt_zl(savings_goal, 0)}</span>"
        f'<span style="color:#34d399;">{goal_pct:.1f}%</span>'
        f"</div>"
        f'<div class="prog-track"><div class="prog-fill" style="width: {goal_pct:.1f}%;"></div></div>'
        f"</div>"
        f"</div>"
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    if is_admin:
        adm_c1, adm_c2, adm_c3 = st.columns([2, 1.3, 1.1])
        with adm_c1:
            with st.expander("Szybkie rozliczenie czynszu", icon=":material/bolt:"):
                with st.form("quick_rent_form", clear_on_submit=True):
                    q_date = st.date_input("Data wpływu", value=today)
                    q_gross = st.number_input(
                        "Kwota czynszu od najemcy (zł)",
                        min_value=0.0,
                        value=2300.0,
                        step=50.0,
                    )
                    q_tax_rate = st.number_input(
                        "Podatek ryczałt (%)",
                        min_value=0.0,
                        max_value=30.0,
                        value=8.5,
                        step=0.5,
                    )
                    q_to_savings = st.number_input(
                        "Ile na Konto Oszczędnościowe (zł)",
                        min_value=0.0,
                        value=1500.0,
                        step=50.0,
                    )
                    q_note = st.text_input(
                        "Opis",
                        placeholder=f"np. Czynsz za {current_month_pl.lower()} {today.year}",
                    )

                    if st.form_submit_button(
                        "Zaksięguj cały miesiąc",
                        icon=":material/check_circle:",
                        use_container_width=True,
                        type="primary",
                    ):
                        calc_tax = round(q_gross * (q_tax_rate / 100.0), 2)
                        calc_net = round(q_gross - calc_tax, 2)
                        now_ts = datetime.now()
                        paid_ym = q_date.strftime("%Y-%m")
                        with engine.begin() as conn:
                            conn.execute(
                                text(
                                    "UPDATE settings SET "
                                    "total_rent_income = COALESCE(total_rent_income, 0) + :net, "
                                    "last_income_netto = :net, last_income_date = :d, "
                                    "total_tax_paid = COALESCE(total_tax_paid, 0) + :tax, "
                                    "last_tax = :tax, last_tax_date = :d, "
                                    "total_savings = COALESCE(total_savings, 0) + :sav, "
                                    "last_savings_add = :sav, last_savings_date = :d, "
                                    "rent_paid_month = :ym "
                                    "WHERE id = 1"
                                ),
                                {
                                    "net": calc_net,
                                    "tax": calc_tax,
                                    "sav": q_to_savings,
                                    "d": now_ts,
                                    "ym": paid_ym,
                                },
                            )
                            conn.execute(
                                text(
                                    "INSERT INTO income_history (payment_date, amount, tax_amount, savings_amount, note) "
                                    "VALUES (:pd, :amt, :tax, :sav, :note)"
                                ),
                                {
                                    "pd": q_date,
                                    "amt": calc_net,
                                    "tax": calc_tax,
                                    "sav": q_to_savings,
                                    "note": q_note
                                    or f"Rozliczenie najmu ({q_date.strftime('%m.%Y')})",
                                },
                            )
                        clear_data_cache()
                        st.success(
                            f"Zaksięgowano: +{fmt_zl(calc_net)} netto i oznaczono {current_month_pl} jako opłacony."
                        )
                        st.rerun()

        with adm_c2:
            pay_btn_label = (
                "Cofnij wpłatę"
                if is_paid_this_month
                else f"{current_month_pl}: Opłacone"
            )
            pay_btn_icon = (
                ":material/undo:" if is_paid_this_month else ":material/check_circle:"
            )
            if st.button(pay_btn_label, icon=pay_btn_icon, use_container_width=True):
                new_ym = "" if is_paid_this_month else current_ym
                with engine.begin() as conn:
                    conn.execute(
                        text("UPDATE settings SET rent_paid_month = :ym WHERE id = 1"),
                        {"ym": new_ym},
                    )
                clear_data_cache()
                st.rerun()

        with adm_c3:
            with st.popover("Cel", icon=":material/flag:", use_container_width=True):
                new_goal = st.number_input(
                    "Kwota celu (zł)", min_value=1000.0, value=savings_goal, step=5000.0
                )
                if st.button("Zapisz cel", use_container_width=True, type="primary"):
                    with engine.begin() as conn:
                        conn.execute(
                            text("UPDATE settings SET savings_goal = :g WHERE id = 1"),
                            {"g": new_goal},
                        )
                    clear_data_cache()
                    st.rerun()

    # Sekcja: Umowa najmu, kaucja i termin ubezpieczenia
    st.markdown(
        f'<div class="section-header">{SVG_SHIELD} <span>Umowa najmu, kaucja i ubezpieczenie</span></div>',
        unsafe_allow_html=True,
    )

    doc_c1, doc_c2 = st.columns(2)

    with doc_c1:
        if lease_end_date:
            days_lease = (lease_end_date - today).days
            lease_date_str = lease_end_date.strftime("%d.%m.%Y")
            if days_lease < 0:
                l_val_html = f'<span style="color:#f87171;">Wygasła {fmt_days(days_lease)} temu</span>'
                l_accent = "accent-rose card-danger"
                l_status_html = f'<div class="fin-badge-red">{SVG_ALERT_SM} Wymaga przedłużenia</div>'
            elif days_lease <= 30:
                l_val_html = (
                    f'<span style="color:#fbbf24;">Za {fmt_days(days_lease)}</span>'
                )
                l_accent = "accent-amber card-warn"
                l_status_html = f'<div class="fin-badge-amber">{SVG_ALERT_SM} Koniec umowy wkrótce</div>'
            else:
                l_val_html = f"Za {fmt_days(days_lease)}"
                l_accent = "accent-sky"
                l_status_html = f'<div class="fin-badge-sky">Kaucja zwrotna: {fmt_zl(deposit_amount, 0)}</div>'

            extra_deposit = (
                f" · Kaucja: {fmt_zl(deposit_amount, 0)}" if days_lease <= 30 else ""
            )
            st.markdown(
                f'<div class="fin-card {l_accent}" style="padding: 16px 18px;">'
                f'<div class="fin-title">{SVG_FILE_SM} Umowa najmu i kaucja</div>'
                f'<div class="fin-value" style="font-size: 1.45rem; margin-bottom: 10px;">{l_val_html}</div>'
                f"{l_status_html}"
                f'<div class="fin-date">{SVG_CLOCK} Koniec umowy: {lease_date_str}{extra_deposit}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="fin-card accent-sky" style="padding: 16px 18px;">'
                f'<div class="fin-title">{SVG_FILE_SM} Umowa najmu i kaucja</div>'
                f'<div class="fin-value" style="font-size: 1.25rem; color:#94a3b8; margin-bottom: 10px;">Nie ustawiono daty</div>'
                f'<div class="fin-badge-sky">Kaucja zwrotna: {fmt_zl(deposit_amount, 0)}</div>'
                f'<div class="fin-date">{SVG_CLOCK} Ustaw datę w panelu Admina</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    with doc_c2:
        if insurance_end_date:
            days_ins = (insurance_end_date - today).days
            ins_date_str = insurance_end_date.strftime("%d.%m.%Y")
            if days_ins < 0:
                i_val_html = f'<span style="color:#f87171;">Wygasło {fmt_days(days_ins)} temu</span>'
                i_accent = "accent-rose card-danger"
                i_badge = (
                    f'<div class="fin-badge-red">{SVG_ALERT_SM} Polisa wygasła</div>'
                )
            elif days_ins <= 30:
                i_val_html = (
                    f'<span style="color:#fbbf24;">Za {fmt_days(days_ins)}</span>'
                )
                i_accent = "accent-amber card-warn"
                i_badge = f'<div class="fin-badge-amber">{SVG_ALERT_SM} Odnów polisę wkrótce</div>'
            else:
                i_val_html = f"Za {fmt_days(days_ins)}"
                i_accent = "accent-emerald"
                i_badge = (
                    f'<div class="fin-badge-green">{SVG_CHECK_SM} Polisa aktywna</div>'
                )

            st.markdown(
                f'<div class="fin-card {i_accent}" style="padding: 16px 18px;">'
                f'<div class="fin-title">{SVG_SHIELD_SM} Koniec ubezpieczenia</div>'
                f'<div class="fin-value" style="font-size: 1.45rem; margin-bottom: 10px;">{i_val_html}</div>'
                f"{i_badge}"
                f'<div class="fin-date">{SVG_CLOCK} Ważne do: {ins_date_str}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="fin-card accent-emerald" style="padding: 16px 18px;">'
                f'<div class="fin-title">{SVG_SHIELD_SM} Koniec ubezpieczenia</div>'
                f'<div class="fin-value" style="font-size: 1.25rem; color:#94a3b8; margin-bottom: 10px;">Nie ustawiono daty</div>'
                f'<div class="fin-badge-amber">{SVG_ALERT_SM} Uzupełnij termin polisy</div>'
                f'<div class="fin-date">{SVG_CLOCK} Ustaw datę w panelu Admina</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    if is_admin:
        with st.expander(
            "Ustawienia umowy, kaucji, płatności i ubezpieczenia",
            icon=":material/edit_calendar:",
            expanded=False,
        ):
            with st.form("legal_dates_form"):
                f_c1, f_c2 = st.columns(2)
                with f_c1:
                    new_lease_end = st.date_input(
                        "Data końca umowy najmu",
                        value=(
                            lease_end_date
                            if lease_end_date
                            else today + timedelta(days=365)
                        ),
                    )
                    new_deposit = st.number_input(
                        "Pobrana kaucja zwrotna (zł)",
                        min_value=0.0,
                        value=deposit_amount,
                        step=100.0,
                    )
                with f_c2:
                    new_ins_end = st.date_input(
                        "Data końca ubezpieczenia mieszkania",
                        value=(
                            insurance_end_date
                            if insurance_end_date
                            else today + timedelta(days=365)
                        ),
                    )
                    new_due_day = st.number_input(
                        "Dzień terminu płatności czynszu (1–28)",
                        min_value=1,
                        max_value=28,
                        value=rent_due_day,
                        step=1,
                    )

                if st.form_submit_button(
                    "Zapisz daty i kaucję",
                    icon=":material/save:",
                    use_container_width=True,
                    type="primary",
                ):
                    with engine.begin() as conn:
                        conn.execute(
                            text(
                                "UPDATE settings SET "
                                "lease_end_date = :le, "
                                "deposit_amount = :dep, "
                                "insurance_end_date = :ie, "
                                "rent_due_day = :dd "
                                "WHERE id = 1"
                            ),
                            {
                                "le": new_lease_end,
                                "dep": new_deposit,
                                "ie": new_ins_end,
                                "dd": int(new_due_day),
                            },
                        )
                    clear_data_cache()
                    st.success("Zapisano ustawienia umowy i ubezpieczenia.")
                    st.rerun()

    st.markdown("---")

    # 1. Sekcja 5 Kafelków Finansowych
    st.markdown(
        f'<div class="section-header">{SVG_WALLET} <span>Kategorie finansowe</span></div>',
        unsafe_allow_html=True,
    )

    r1_c1, r1_c2 = st.columns(2)
    with r1_c1:
        render_tile(TILES[0], 0)
    with r1_c2:
        render_tile(TILES[1], 1)

    r2_c1, r2_c2 = st.columns(2)
    with r2_c1:
        render_tile(TILES[2], 2)
    with r2_c2:
        render_tile(TILES[3], 3)

    r3_c1, r3_c2 = st.columns(2)
    with r3_c1:
        render_tile(TILES[4], 4)

    with r3_c2:
        pie_vals = [v_savings, v_renov, v_tax, v_other]
        if sum(pie_vals) > 0:
            fig_pie = go.Figure(
                data=[
                    go.Pie(
                        labels=["Oszczędności", "Remonty", "Podatek", "Inne"],
                        values=pie_vals,
                        hole=0.62,
                        marker=dict(
                            colors=["#38bdf8", "#f43f5e", "#f59e0b", "#a855f7"],
                            line=dict(color="#0f172a", width=2),
                        ),
                        textinfo="percent",
                        textfont=dict(size=11, color="#f8fafc"),
                        hovertemplate="<b>%{label}</b><br>%{value:,.0f} zł (%{percent})<extra></extra>",
                    )
                ]
            )
            fig_pie.update_layout(
                height=175,
                margin=dict(l=5, r=5, t=10, b=5),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="middle",
                    y=0.5,
                    xanchor="left",
                    x=0.95,
                    font=dict(size=10, color="#cbd5e1"),
                ),
            )
            st.plotly_chart(
                fig_pie, use_container_width=True, config={"displayModeBar": False}
            )

    # Historia rozliczeń czynszu z możliwością bezpiecznego usuwania i cofania kwot (dla Admina)
    if not df_history.empty:
        with st.expander(
            "Ostatnie rozliczenia czynszu", icon=":material/receipt_long:"
        ):
            for _, hrow in df_history.iterrows():
                h_id = int(hrow["id"])
                h_amt_num = float(hrow["amount"])
                h_tax_num = float(hrow["tax_amount"])
                h_sav_num = float(hrow["savings_amount"])
                h_amt = fmt_zl(h_amt_num, 2)
                h_tax = fmt_zl(h_tax_num, 2)
                sav_meta = (
                    f" · Oszczędności: {fmt_zl(h_sav_num, 0)}" if h_sav_num > 0 else ""
                )

                h_html = (
                    f'<div class="activity-row">'
                    f"<div>"
                    f'<div class="activity-note">{hrow["note"] or "Wpłata najmu"}</div>'
                    f'<div class="activity-meta">{hrow["payment_date"]} · Podatek: {h_tax}{sav_meta}</div>'
                    f"</div>"
                    f'<div class="activity-amount">+{h_amt}</div>'
                    f"</div>"
                )

                if is_admin:
                    hc1, hc2 = st.columns([4.2, 1.1])
                    hc1.markdown(h_html, unsafe_allow_html=True)
                    with hc2:
                        with st.popover(
                            "Usuń", icon=":material/delete:", use_container_width=True
                        ):
                            revert_totals = st.checkbox(
                                "Cofnij też kwoty z kafelków",
                                value=True,
                                key=f"rev_h_{h_id}",
                            )
                            st.caption(
                                f"Przychód: -{h_amt} · Podatek: -{h_tax}"
                                + (
                                    f" · Oszczędności: -{fmt_zl(h_sav_num, 0)}"
                                    if h_sav_num > 0
                                    else ""
                                )
                            )
                            if st.button(
                                "Potwierdź usunięcie",
                                icon=":material/delete_forever:",
                                key=f"del_h_{h_id}",
                                use_container_width=True,
                                type="primary",
                            ):
                                with engine.begin() as conn:
                                    conn.execute(
                                        text(
                                            "DELETE FROM income_history WHERE id = :id"
                                        ),
                                        {"id": h_id},
                                    )
                                    if revert_totals:
                                        conn.execute(
                                            text(
                                                "UPDATE settings SET "
                                                "total_rent_income = GREATEST(0, COALESCE(total_rent_income, 0) - :net), "
                                                "total_tax_paid = GREATEST(0, COALESCE(total_tax_paid, 0) - :tax), "
                                                "total_savings = GREATEST(0, COALESCE(total_savings, 0) - :sav) "
                                                "WHERE id = 1"
                                            ),
                                            {
                                                "net": h_amt_num,
                                                "tax": h_tax_num,
                                                "sav": h_sav_num,
                                            },
                                        )
                                clear_data_cache()
                                st.rerun()
                else:
                    st.markdown(h_html, unsafe_allow_html=True)

    st.markdown("---")

    # 2. Sekcja Liczników (Prąd, Woda zimna, Gaz) + Wykres zużycia
    st.markdown(
        f'<div class="section-header">{SVG_GAUGE} <span>Stany liczników (Prąd, Woda zimna, Gaz)</span></div>',
        unsafe_allow_html=True,
    )

    meter_configs = [
        ("Prąd (kWh)", SVG_BOLT, "accent-amber"),
        ("Woda zimna (m³)", SVG_DROP, "accent-sky"),
        ("Gaz (m³)", SVG_FLAME, "accent-rose"),
    ]
    meter_types = [m[0] for m in meter_configs]
    m_cols = st.columns(3)

    for idx, (m_name, m_icon, m_accent) in enumerate(meter_configs):
        sub = (
            df_meters[df_meters["meter_type"] == m_name]
            if not df_meters.empty
            else pd.DataFrame()
        )
        with m_cols[idx]:
            if not sub.empty:
                val = float(sub.iloc[0]["value"])
                date_m = sub.iloc[0]["reading_date"]
                diff_str = "Odczyt bazowy"
                if len(sub) > 1:
                    diff = val - float(sub.iloc[1]["value"])
                    diff_str = f"Zużycie: {diff:+.1f}"
                m_html = (
                    f'<div class="fin-card {m_accent}" style="padding: 15px;">'
                    f'<div class="fin-title">{m_icon} {m_name}</div>'
                    f'<div class="fin-value" style="font-size: 1.35rem; margin-bottom: 8px;"><span class="gsap-counter" data-target="{val:.2f}" data-decimals="2" data-suffix="">{fmt_num(val, 2)}</span></div>'
                    f'<div class="fin-badge-green">{diff_str}</div>'
                    f'<div class="fin-date">{SVG_CLOCK} {date_m}</div>'
                    f"</div>"
                )
                st.markdown(m_html, unsafe_allow_html=True)
            else:
                st.markdown(
                    f'<div class="fin-card {m_accent}" style="padding: 15px;">'
                    f'<div class="fin-title">{m_icon} {m_name}</div>'
                    f'<div class="fin-value" style="font-size: 1.05rem; color: #64748b;">Brak danych</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

    df_filtered_meters = (
        df_meters[df_meters["meter_type"].isin(meter_types)].copy()
        if not df_meters.empty
        else pd.DataFrame()
    )
    if len(df_filtered_meters) >= 2:
        with st.expander(
            "Wykres zużycia mediów w czasie", icon=":material/show_chart:"
        ):
            chosen_m = st.selectbox(
                "Wybierz medium do analizy", meter_types, key="chart_meter_sel"
            )
            sub_chart = df_filtered_meters[
                df_filtered_meters["meter_type"] == chosen_m
            ].sort_values("reading_date")
            if len(sub_chart) >= 2:
                fig_m = go.Figure()
                fig_m.add_trace(
                    go.Scatter(
                        x=sub_chart["reading_date"],
                        y=sub_chart["value"],
                        mode="lines+markers",
                        name="Stan licznika",
                        line=dict(color="#38bdf8", width=3),
                        marker=dict(size=7, color="#10b981"),
                        fill="tozeroy",
                        fillcolor="rgba(56, 189, 248, 0.10)",
                    )
                )
                fig_m.update_layout(
                    height=220,
                    margin=dict(l=10, r=10, t=15, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#cbd5e1"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                )
                st.plotly_chart(
                    fig_m, use_container_width=True, config={"displayModeBar": False}
                )
            else:
                st.info(
                    "Dodaj co najmniej 2 odczyty tego licznika, aby zobaczyć wykres trendu."
                )

    if is_admin:
        with st.expander(
            "Dodaj nowy odczyt licznika", icon=":material/add_circle:", expanded=False
        ):
            with st.form("meter_f", clear_on_submit=True):
                m_date = st.date_input("Data odczytu", value=today)
                m_type = st.selectbox("Licznik", meter_types)
                m_val = st.number_input(
                    "Wskazanie licznika", min_value=0.0, step=0.1, format="%.2f"
                )
                m_note = st.text_input("Notatka (opcjonalnie)")

                if st.form_submit_button(
                    "Zapisz odczyt",
                    icon=":material/save:",
                    use_container_width=True,
                    type="primary",
                ):
                    with engine.begin() as conn:
                        conn.execute(
                            text(
                                "INSERT INTO meters (reading_date, meter_type, value, note)"
                                " VALUES (:d, :t, :v, :n)"
                            ),
                            {"d": m_date, "t": m_type, "v": m_val, "n": m_note},
                        )
                    clear_data_cache()
                    st.rerun()

    with st.expander("Historia pomiarów", icon=":material/history:"):
        if not df_filtered_meters.empty:
            for _, row in df_filtered_meters.iterrows():
                with st.container(border=True):
                    c_m1, c_m2 = st.columns([3, 1])
                    c_m1.markdown(
                        f"**{row['meter_type']}** — Stan: **{row['value']:.2f}**"
                    )
                    c_m1.caption(
                        f"Data: {row['reading_date']} | {row['note'] or 'Brak notatki'}"
                    )
                    if is_admin:
                        if c_m2.button(
                            "Usuń",
                            icon=":material/delete:",
                            key=f"del_m_{row['id']}",
                            use_container_width=True,
                        ):
                            with engine.begin() as conn:
                                conn.execute(
                                    text("DELETE FROM meters WHERE id=:id"),
                                    {"id": row["id"]},
                                )
                            clear_data_cache()
                            st.rerun()
        else:
            st.info("Brak zapisanych odczytów.")

    st.markdown("---")

    # 3. Sekcja Remontów i Zadań
    st.markdown(
        f'<div class="section-header">{SVG_WRENCH} <span>Plan remontów i zadań</span></div>',
        unsafe_allow_html=True,
    )

    if not df_tasks.empty:
        total_t = len(df_tasks)
        done_t = len(df_tasks[df_tasks["status"] == "Zrobione"])
        pct_t = (done_t / total_t) * 100.0 if total_t > 0 else 0.0
        rem_budget = float(
            df_tasks[df_tasks["status"] != "Zrobione"]["estimated_cost"].sum()
        )

        st.markdown(
            f'<div class="fin-card accent-purple" style="padding: 15px 18px; margin-bottom: 14px;">'
            f'<div class="prog-head" style="margin-bottom: 8px;">'
            f"<span>Postęp prac: <strong>{done_t} / {total_t}</strong> ukończonych</span>"
            f'<span style="color:#c084fc;">{pct_t:.0f}% · Planowany koszt pozostałych: {fmt_zl(rem_budget, 0)}</span>'
            f"</div>"
            f'<div class="prog-track"><div class="prog-fill-purple" style="width: {pct_t:.0f}%;"></div></div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    if is_admin:
        with st.expander(
            "Dodaj nowe zadanie remontowe", icon=":material/add_task:", expanded=False
        ):
            with st.form("task_f", clear_on_submit=True):
                t_title = st.text_input("Opis zadania lub zakupu")
                t_prio = st.selectbox("Priorytet", ["Pilne", "Standard", "Drobiazg"])
                t_cost = st.number_input(
                    "Szacowany koszt (zł)", min_value=0.0, step=50.0
                )
                t_who = st.text_input(
                    "Osoba odpowiedzialna", placeholder="np. Hubert / Hydraulik"
                )

                if (
                    st.form_submit_button(
                        "Dodaj zadanie",
                        icon=":material/check:",
                        use_container_width=True,
                        type="primary",
                    )
                    and t_title
                ):
                    with engine.begin() as conn:
                        conn.execute(
                            text(
                                "INSERT INTO renovations (title, priority, status,"
                                " estimated_cost, assigned_to) VALUES (:t, :p, 'Do"
                                " zrobienia', :c, :w)"
                            ),
                            {"t": t_title, "p": t_prio, "c": t_cost, "w": t_who},
                        )
                    clear_data_cache()
                    st.rerun()

    if not df_tasks.empty:
        for _, row in df_tasks.iterrows():
            with st.container(border=True):
                prio_badge = format_priority_badge(row["priority"])
                st_badge = format_status_badge(row["status"])
                st.markdown(
                    f"{prio_badge} <strong style='color:#f8fafc; font-size:0.95rem;'>{row['title']}</strong> {st_badge}",
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"Szacowany koszt: **{fmt_zl(float(row['estimated_cost']), 0)}** · Wykonawca: **{row['assigned_to'] or '-'}**"
                )
                if is_admin:
                    b1, b2, b3 = st.columns(3)
                    if row["status"] != "W trakcie":
                        if b1.button(
                            "W trakcie",
                            icon=":material/pending:",
                            key=f"p_{row['id']}",
                            use_container_width=True,
                        ):
                            with engine.begin() as conn:
                                conn.execute(
                                    text(
                                        "UPDATE renovations SET status='W trakcie' WHERE id=:id"
                                    ),
                                    {"id": row["id"]},
                                )
                            clear_data_cache()
                            st.rerun()
                    if row["status"] != "Zrobione":
                        if b2.button(
                            "Zrobione",
                            icon=":material/task_alt:",
                            key=f"d_{row['id']}",
                            use_container_width=True,
                        ):
                            with engine.begin() as conn:
                                conn.execute(
                                    text(
                                        "UPDATE renovations SET status='Zrobione' WHERE id=:id"
                                    ),
                                    {"id": row["id"]},
                                )
                            clear_data_cache()
                            st.rerun()
                    if b3.button(
                        "Usuń",
                        icon=":material/delete:",
                        key=f"del_{row['id']}",
                        use_container_width=True,
                    ):
                        with engine.begin() as conn:
                            conn.execute(
                                text("DELETE FROM renovations WHERE id=:id"),
                                {"id": row["id"]},
                            )
                        clear_data_cache()
                        st.rerun()
    else:
        st.info("Brak zadań na liście.")


# =========================================================
# WIDOK 2: STRONA OSZCZĘDNOŚCI I PROCENTU SKŁADANEGO
# =========================================================
elif st.session_state.page == "compound":
    st.markdown(
        f'<div class="section-header">{SVG_CHART} <span>Stan konta oszczędnościowego i prognoza</span></div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Wyliczenia opierają się na aktualnym saldzie oszczędności oraz uwzględniają 19% podatku od zysków kapitałowych."
    )

    current_savings = TILES[2]["val"]
    earned_interest = get_val("earned_interest", 0.0)
    db_month = get_val("monthly_deposit", 1500.0)
    db_rate = get_val("interest_rate", 6.0)
    own_contrib = max(0.0, current_savings - earned_interest)

    cur1, cur2 = st.columns(2)
    with cur1:
        st.markdown(
            f'<div class="fin-card accent-sky" style="padding: 18px;">'
            f'<div class="fin-title">Aktualnie na koncie</div>'
            f'<div class="fin-value" style="font-size: 1.65rem; margin-bottom: 10px;"><span class="gsap-counter" data-target="{current_savings:.2f}" data-decimals="2" data-suffix=" zł">{fmt_zl(current_savings, 2)}</span></div>'
            f'<div class="fin-badge-green">Stała dopłata: +{fmt_zl(db_month, 0)} / mies.</div>'
            f'<div class="fin-date">{SVG_CLOCK} Oprocentowanie: {db_rate:.2f}% w skali roku</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with cur2:
        st.markdown(
            f'<div class="fin-card accent-emerald" style="padding: 18px;">'
            f'<div class="fin-title">Dotychczas zarobione z odsetek</div>'
            f'<div class="fin-value" style="font-size: 1.65rem; color: #34d399; margin-bottom: 10px;">+<span class="gsap-counter" data-target="{earned_interest:.2f}" data-decimals="2" data-suffix=" zł">{fmt_zl(earned_interest, 2)}</span></div>'
            f'<div class="fin-badge-green"><span class="fin-arrow-up">{SVG_ARROW_UP}</span> Zysk wypracowany do dziś</div>'
            f'<div class="fin-date">{SVG_CLOCK} Wkład własny: {fmt_zl(own_contrib, 2)}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    if is_admin:
        with st.expander(
            "Konfiguracja parametrów oszczędności",
            icon=":material/settings:",
            expanded=False,
        ):
            with st.form("admin_savings_settings"):
                new_earned = st.number_input(
                    "Dotychczas wypracowane odsetki (zł)",
                    min_value=0.0,
                    value=earned_interest,
                    step=50.0,
                )
                new_month = st.number_input(
                    "Miesięczna dopłata z najmu (zł)",
                    min_value=0.0,
                    value=db_month,
                    step=100.0,
                )
                new_rate = st.number_input(
                    "Roczne oprocentowanie konta (%)",
                    min_value=0.1,
                    max_value=25.0,
                    value=db_rate,
                    step=0.25,
                )
                if st.form_submit_button(
                    "Zapisz parametry",
                    icon=":material/save:",
                    use_container_width=True,
                    type="primary",
                ):
                    with engine.begin() as conn:
                        conn.execute(
                            text(
                                "UPDATE settings SET earned_interest=:e, monthly_deposit=:m, interest_rate=:r WHERE id=1"
                            ),
                            {"e": new_earned, "m": new_month, "r": new_rate},
                        )
                    clear_data_cache()
                    st.success("Zaktualizowano parametry oszczędności.")
                    st.rerun()

    daily_gross = current_savings * (db_rate / 100.0) / 365.0
    daily_net = daily_gross * 0.81
    monthly_interest_net = daily_net * 30.41

    months_to_2030 = max(1, (2030 - today.year) * 12 + (12 - today.month))
    months_to_2035 = max(1, (2035 - today.year) * 12 + (12 - today.month))
    eff_monthly_rate_net = ((db_rate * 0.81) / 100.0) / 12.0

    def calc_future_net(months_count):
        b, c = current_savings, current_savings
        for _ in range(months_count):
            b += (b * eff_monthly_rate_net) + db_month
            c += db_month
        return round(b, 2), round(b - c, 2)

    val_2030, prof_2030 = calc_future_net(months_to_2030)
    val_2035, prof_2035 = calc_future_net(months_to_2035)

    st.markdown(
        f'<div class="section-header">{SVG_WALLET} <span>Prognoza kapitału i zysk dzienny (netto)</span></div>',
        unsafe_allow_html=True,
    )

    k_top1, k_top2, k_top3 = st.columns(3)
    with k_top1:
        st.markdown(
            f'<div class="fin-card accent-emerald" style="padding: 16px;">'
            f'<div class="fin-title">Dzienny przychód</div>'
            f'<div class="fin-value" style="font-size: 1.38rem; margin-bottom: 8px;">+<span class="gsap-counter" data-target="{daily_net:.2f}" data-decimals="2" data-suffix=" zł">{fmt_zl(daily_net, 2)}</span></div>'
            f'<div class="fin-badge-green">~{fmt_zl(monthly_interest_net, 0)} / mies.</div>'
            f'<div class="fin-date">{SVG_CLOCK} Brutto: {fmt_zl(daily_gross, 2)} / dzień</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with k_top2:
        st.markdown(
            f'<div class="fin-card accent-sky" style="padding: 16px;">'
            f'<div class="fin-title">Koniec 2030 r.</div>'
            f'<div class="fin-value" style="font-size: 1.38rem; margin-bottom: 8px;"><span class="gsap-counter" data-target="{val_2030:.0f}" data-decimals="0" data-suffix=" zł">{fmt_zl(val_2030, 0)}</span></div>'
            f'<div class="fin-badge-green">+{fmt_zl(prof_2030, 0)} odsetek</div>'
            f'<div class="fin-date">{SVG_CLOCK} Za {months_to_2030} mies. (netto)</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with k_top3:
        st.markdown(
            f'<div class="fin-card accent-purple" style="padding: 16px;">'
            f'<div class="fin-title">Koniec 2035 r.</div>'
            f'<div class="fin-value" style="font-size: 1.38rem; margin-bottom: 8px;"><span class="gsap-counter" data-target="{val_2035:.0f}" data-decimals="0" data-suffix=" zł">{fmt_zl(val_2035, 0)}</span></div>'
            f'<div class="fin-badge-green">+{fmt_zl(prof_2035, 0)} odsetek</div>'
            f'<div class="fin-date">{SVG_CLOCK} Za {months_to_2035} mies. (netto)</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    history = []
    bal, con = current_savings, current_savings
    for m in range(1, (10 * 12) + 1):
        bal += (bal * eff_monthly_rate_net) + db_month
        con += db_month
        if m % 12 == 0:
            yr = int(m / 12)
            history.append(
                {
                    "Rok": yr,
                    "Okres": f"{yr} l. ({today.year + yr})",
                    "Wpłacony kapitał (zł)": round(con),
                    "Przyszłe odsetki netto (zł)": round(bal - con),
                    "Kapitał końcowy netto (zł)": round(bal),
                }
            )

    df_c = pd.DataFrame(history)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df_c["Okres"],
            y=df_c["Wpłacony kapitał (zł)"],
            name="Wpłacony kapitał",
            marker=dict(color="#38bdf8", cornerradius=6),
        )
    )
    fig.add_trace(
        go.Bar(
            x=df_c["Okres"],
            y=df_c["Przyszłe odsetki netto (zł)"],
            name="Zysk netto (po podatku)",
            marker=dict(color="#10b981", cornerradius=6),
        )
    )
    fig.update_layout(
        barmode="stack",
        height=340,
        margin=dict(l=10, r=10, t=25, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0", family="Plus Jakarta Sans"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown(
        f'<div class="section-header">{SVG_LIST} <span>Projekcja 10-letnia (rok po roku)</span></div>',
        unsafe_allow_html=True,
    )
    st.dataframe(df_c.set_index("Rok"), use_container_width=True)

# Animacja liczników GSAP + śnieg + ikona aplikacji
render_snow_and_animations(mode="dashboard", run_gsap=True, is_winter=IS_WINTER)
