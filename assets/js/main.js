(function () {
	'use strict';
	var root = document.documentElement;
	var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
	var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

	/* ===================== Theme ===================== */
	$$('[data-theme-toggle]').forEach(function (b) {
		b.addEventListener('click', function () {
			var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
			root.dataset.theme = next;
			try { localStorage.setItem('wk-theme', next); } catch (e) {}
		});
	});

	/* ===================== Mobile Menu ===================== */
	var bar = document.querySelector('.bar');
	var burger = document.querySelector('.burger');
	function menu(open) {
		bar.classList.toggle('open', open);
		burger.setAttribute('aria-expanded', open);
	}
	burger.addEventListener('click', function () { menu(!bar.classList.contains('open')); });
	document.addEventListener('keydown', function (e) { if (e.key === 'Escape') menu(false); });
	document.addEventListener('click', function (e) { if (!bar.contains(e.target)) menu(false); });

	/* ===================== Split Text Into Words ===================== */
	function split(el) {
		var n = 0;
		(function walk(node) {
			Array.prototype.slice.call(node.childNodes).forEach(function (c) {
				if (c.nodeType === 1) return walk(c);
				if (c.nodeType !== 3) return;
				var f = document.createDocumentFragment();
				c.data.split(/(\s+)/).forEach(function (t) {
					if (!t) return;
					if (/^\s+$/.test(t)) return f.appendChild(document.createTextNode(' '));
					var s = document.createElement('span');
					s.className = 'w';
					s.style.setProperty('--n', n++);
					s.textContent = t;
					f.appendChild(s);
				});
				node.replaceChild(f, c);
			});
		})(el);
	}
	$$('[data-words], [data-ink]').forEach(split);

	/* ===================== Reveal On Scroll ===================== */
	var io = new IntersectionObserver(function (list) {
		list.forEach(function (x) {
			if (!x.isIntersecting) return;
			x.target.classList.add('in');
			io.unobserve(x.target);
		});
	}, { rootMargin: '0px 0px -8% 0px' });
	$$('[data-up], [data-words]').forEach(function (el) { io.observe(el); });

	/* ===================== Scroll Ink and Parallax ===================== */
	var inks = $$('[data-ink]').map(function (el) { return { el: el, w: $$('.w', el) }; });
	var pics = calm ? [] : $$('.photo img');
	var queued = false;
	function paint() {
		queued = false;
		var h = innerHeight;
		inks.forEach(function (o) {
			var r = o.el.getBoundingClientRect();
			var p = (h * 0.85 - r.top) / (h * 0.45 + r.height * 0.5);
			var on = Math.round(Math.max(0, Math.min(1, p)) * o.w.length);
			o.w.forEach(function (s, i) { s.classList.toggle('on', i < on); });
		});
		pics.forEach(function (img) {
			var r = img.parentNode.getBoundingClientRect();
			if (r.bottom < 0 || r.top > h) return;
			var p = Math.max(0, Math.min(1, (h - r.top) / (h + r.height)));
			img.style.transform = 'translateY(' + (-p * 13.7).toFixed(2) + '%)';
		});
	}
	function queue() { if (!queued) { queued = true; requestAnimationFrame(paint); } }
	addEventListener('scroll', queue, { passive: true });
	addEventListener('resize', queue);
	paint();

	/* ===================== FAQ: One Open At A Time ===================== */
	$$('.faq details').forEach(function (d, i, all) {
		d.addEventListener('toggle', function () {
			if (d.open) all.forEach(function (o) { if (o !== d) o.open = false; });
		});
	});

	/* ===================== Local Times ===================== */
	function clocks() {
		$$('[data-tz]').forEach(function (el) {
			el.textContent = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: el.dataset.tz }).format(new Date());
		});
	}
	clocks();
	setInterval(clocks, 30000);

	/* ===================== Messages (WhatsApp or Email) ===================== */
	var WA = 'https://wa.me/8801750300958?text=';
	var ask = document.querySelector('.ask form');
	if (ask) ask.addEventListener('submit', function (e) {
		e.preventDefault();
		open(WA + encodeURIComponent('Hi Kamrul, ' + ask.q.value.trim()), '_blank', 'noopener');
	});
	var form = document.querySelector('.form');
	if (form) form.addEventListener('submit', function (e) {
		e.preventDefault();
		var v = function (k) { return form.elements[k].value.trim(); };
		var text = 'Hi Kamrul, I am ' + v('name') + (v('company') ? ' from ' + v('company') : '') + '.\n'
			+ 'I need help with: ' + v('topic') + '\n'
			+ (v('website') ? 'Website: ' + v('website') + '\n' : '')
			+ 'Email: ' + v('email') + '\n\n' + v('message');
		if (e.submitter && e.submitter.value === 'email') {
			location.href = 'mailto:contact@webkamrul.com?subject=' + encodeURIComponent('New enquiry: ' + v('topic')) + '&body=' + encodeURIComponent(text);
		} else {
			open(WA + encodeURIComponent(text), '_blank', 'noopener');
		}
	});
})();
