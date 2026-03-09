/**
 * FlavourShare — Main JavaScript
 * Handles: navbar scroll, preloader, modals, flash alerts,
 *          form validation, animations, back-to-top, mobile nav
 */

'use strict';

// ── Preloader ────────────────────────────────────────────────
window.addEventListener('load', () => {
    const pre = document.getElementById('preloader');
    if (pre) {
        setTimeout(() => pre.classList.add('hidden'), 400);
        setTimeout(() => pre.remove(), 1000);
    }
    // Trigger initial fade-up elements
    observeFadeElements();
});


// ── Navbar scroll effect (inspired by TheGrill) ──────────────
const mainNav = document.getElementById('mainNav');
if (mainNav) {
    const onScroll = () => {
        if (window.scrollY > 60) mainNav.classList.add('scrolled');
        else                      mainNav.classList.remove('scrolled');
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
}

// ── Mobile nav toggle ────────────────────────────────────────
const hamburger  = document.getElementById('navHamburger');
const mobileNav  = document.getElementById('mobileNav');
if (hamburger && mobileNav) {
    hamburger.addEventListener('click', () => {
        mobileNav.classList.toggle('open');
    });
}


// ── Flash alerts auto-dismiss ────────────────────────────────
document.querySelectorAll('.flash-close').forEach(btn => {
    btn.addEventListener('click', () => {
        const alert = btn.closest('.flash-alert');
        alert.style.opacity = '0';
        alert.style.transform = 'translateX(30px)';
        setTimeout(() => alert.remove(), 350);
    });
});
// Auto dismiss after 5 seconds
document.querySelectorAll('.flash-alert').forEach((alert, i) => {
    setTimeout(() => {
        alert.style.transition = 'opacity 0.4s ease';
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 400);
    }, 5000 + i * 300);
});


// ── Modal system ─────────────────────────────────────────────
function openModal(id) {
    const overlay = document.getElementById(id);
    if (!overlay) return;
    overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
}
function closeModal(id) {
    const overlay = document.getElementById(id);
    if (!overlay) return;
    overlay.classList.remove('open');
    document.body.style.overflow = '';
}
// Close modal on overlay click
document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', e => {
        if (e.target === overlay) closeModal(overlay.id);
    });
});
// Escape key closes modals
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal-overlay.open').forEach(m => {
            closeModal(m.id);
        });
    }
});


// ── Delete confirmation ──────────────────────────────────────
function confirmDelete(formId, name) {
    if (confirm(`Delete "${name}"?\n\nThis cannot be undone.`)) {
        document.getElementById(formId).submit();
    }
}


// ── Edit skill: open modal + fill values ─────────────────────
function openEditSkill(id, name, level, desc) {
    document.getElementById('editSkillForm').action = `/skill/edit/${id}`;
    document.getElementById('editSkillName').value  = name;
    document.getElementById('editSkillLevel').value = level;
    document.getElementById('editSkillDesc').value  = desc;
    openModal('editSkillModal');
}
function openEditTech(id, name, cat, desc, icon) {
    document.getElementById('editTechForm').action     = `/technology/edit/${id}`;
    document.getElementById('editTechName').value      = name;
    document.getElementById('editTechCategory').value  = cat;
    document.getElementById('editTechDesc').value      = desc;
    document.getElementById('editTechIcon').value      = icon;
    openModal('editTechModal');
}


// ── Password strength ────────────────────────────────────────
function initPasswordStrength(inputId, fillId, textId) {
    const input = document.getElementById(inputId);
    const fill  = document.getElementById(fillId);
    const text  = document.getElementById(textId);
    if (!input || !fill) return;

    input.addEventListener('input', () => {
        const pw = input.value;
        let score = 0;
        if (pw.length >= 6)             score++;
        if (pw.length >= 10)            score++;
        if (/[A-Z]/.test(pw))          score++;
        if (/[0-9]/.test(pw))          score++;
        if (/[^A-Za-z0-9]/.test(pw))  score++;

        const pct    = (score / 5) * 100;
        const colors = ['#e74c3c','#e67e22','#f1c40f','#27ae60','#1a7a4b'];
        const labels = ['Very Weak','Weak','Fair','Strong','Very Strong'];

        fill.style.width      = pct + '%';
        fill.style.background = colors[score - 1] || '#e74c3c';
        if (text) {
            text.textContent = score > 0 ? labels[score - 1] : '';
            text.style.color  = colors[score - 1] || '';
        }
    });
}
initPasswordStrength('password',     'strengthFill', 'strengthText');
initPasswordStrength('new_password', 'strengthFill', 'strengthText');


// ── Toggle password visibility ───────────────────────────────
window.togglePassword = function(inputId, btnId) {
    const input = document.getElementById(inputId);
    const btn   = document.getElementById(btnId);
    if (!input) return;
    const isPass = input.type === 'password';
    input.type = isPass ? 'text' : 'password';
    if (btn) btn.innerHTML = isPass
        ? '<i class="bi bi-eye-slash"></i>'
        : '<i class="bi bi-eye"></i>';
};


// ── Image preview ────────────────────────────────────────────
const imgInput = document.getElementById('image_url');
const imgPrev  = document.getElementById('imagePreview');
if (imgInput && imgPrev) {
    imgInput.addEventListener('input', () => {
        const url = imgInput.value.trim();
        if (url) {
            imgPrev.src = url;
            imgPrev.style.display = 'block';
            imgPrev.onerror = () => { imgPrev.style.display = 'none'; };
        } else {
            imgPrev.style.display = 'none';
        }
    });
    // Show existing image on edit pages
    if (imgInput.value) {
        imgPrev.src = imgInput.value;
        imgPrev.style.display = 'block';
    }
}


// ── Client-side form validation ──────────────────────────────
window.validateRegister = function() {
    clearErrors();
    let ok = true;
    const username = v('username'), email = v('email'),
          password = v('password'), confirm = v('confirm_password');

    if (!username || username.length < 3) { showErr('username', 'Min 3 characters'); ok = false; }
    if (!email || !email.includes('@'))   { showErr('email', 'Valid email required'); ok = false; }
    if (!password || password.length < 6) { showErr('password', 'Min 6 characters');  ok = false; }
    if (password !== confirm)              { showErr('confirm_password', 'Passwords must match'); ok = false; }
    return ok;
};

window.validateLogin = function() {
    clearErrors();
    let ok = true;
    if (!v('email') || !v('email').includes('@')) { showErr('email', 'Valid email required'); ok = false; }
    if (!v('password'))                            { showErr('password', 'Password required');  ok = false; }
    return ok;
};

window.validateRecipe = function() {
    clearErrors();
    let ok = true;
    if (!v('title'))        { showErr('title', 'Title required');        ok = false; }
    if (!v('description'))  { showErr('description', 'Description required'); ok = false; }
    if (!v('ingredients'))  { showErr('ingredients', 'Ingredients required'); ok = false; }
    if (!v('instructions')) { showErr('instructions', 'Instructions required'); ok = false; }
    return ok;
};

function v(id) {
    const el = document.getElementById(id);
    return el ? el.value.trim() : '';
}
function showErr(id, msg) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add('invalid');
    const err = document.createElement('div');
    err.className = 'form-error';
    err.textContent = msg;
    el.parentNode.insertBefore(err, el.nextSibling);
    el.focus();
}
function clearErrors() {
    document.querySelectorAll('.invalid').forEach(e => e.classList.remove('invalid'));
    document.querySelectorAll('.form-error').forEach(e => e.remove());
}


// ── Live search on explore page ──────────────────────────────
const searchInput = document.getElementById('liveSearch');
if (searchInput) {
    searchInput.addEventListener('input', function() {
        const q = this.value.toLowerCase();
        document.querySelectorAll('.recipe-card-wrapper').forEach(card => {
            const title = card.querySelector('.recipe-card-title');
            card.style.display = title && title.textContent.toLowerCase().includes(q) ? '' : 'none';
        });
    });
}


// ── Character counter ────────────────────────────────────────
function charCounter(textareaId, counterId, max) {
    const ta = document.getElementById(textareaId);
    const ct = document.getElementById(counterId);
    if (!ta || !ct) return;
    const update = () => {
        const left = max - ta.value.length;
        ct.textContent = `${left} characters remaining`;
        ct.style.color = left < 30 ? '#e74c3c' : 'rgba(255,255,255,0.3)';
    };
    ta.addEventListener('input', update);
    update();
}
charCounter('description', 'descCounter', 500);


// ── Back to top ──────────────────────────────────────────────
const btt = document.getElementById('back-to-top');
if (btt) {
    window.addEventListener('scroll', () => {
        btt.classList.toggle('visible', window.scrollY > 400);
    }, { passive: true });
    btt.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}


// ── Intersection Observer — fade-up elements ─────────────────
function observeFadeElements() {
    const els = document.querySelectorAll('.fade-up');
    if (!els.length) return;
    const obs = new IntersectionObserver(entries => {
        entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); obs.unobserve(e.target); } });
    }, { threshold: 0.12 });
    els.forEach(el => obs.observe(el));
}
document.addEventListener('DOMContentLoaded', observeFadeElements);


// ── Tooltip initializer ──────────────────────────────────────
document.querySelectorAll('[data-tooltip]').forEach(el => {
    el.style.position = 'relative';
    el.addEventListener('mouseenter', () => {
        const tip = document.createElement('div');
        tip.className = 'tooltip-box';
        tip.textContent = el.dataset.tooltip;
        tip.style.cssText = 'position:absolute;bottom:calc(100%+6px);left:50%;transform:translateX(-50%);background:#222;color:#fff;font-size:0.75rem;padding:4px 10px;border-radius:4px;white-space:nowrap;z-index:999;pointer-events:none;';
        el.appendChild(tip);
    });
    el.addEventListener('mouseleave', () => {
        const tip = el.querySelector('.tooltip-box');
        if (tip) tip.remove();
    });
});
