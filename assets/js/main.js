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
	if (!form) return;

	/* ===================== Contact Form ===================== */
	var url = form.dataset.endpoint;
	var sendBtn = form.querySelector('button[value="send"]');
	var label = sendBtn.querySelector('.lbl');
	var msg = form.querySelector('.msg');
	var stamp = null, human = '', widget = null, blocked = false, booted = false;
	var ERRORS = {
		too_fast: 'That was quick! Please wait a few seconds and press Send again.',
		rate_limited: 'You have already sent 3 messages today. I will reply soon.',
		captcha: 'The spam check could not finish, so your message was not sent.',
		missing_fields: 'Please add your name, a valid email and a message.'
	};
	var v = function (k) { return form.elements[k].value.trim(); };
	function details() {
		return (v('company') ? 'Business: ' + v('company') + '\n' : '') + (v('website') ? 'Website: ' + v('website') + '\n' : '');
	}
	function waLink() {
		return WA + encodeURIComponent('Hi Kamrul, I am ' + v('name') + '.\nI need help with: ' + v('topic') + '\n' + details() + 'Email: ' + v('email') + '\n\n' + v('message'));
	}
	function mailLink() {
		return 'mailto:contact@webkamrul.com?subject=' + encodeURIComponent('New enquiry: ' + v('topic')) + '&body=' + encodeURIComponent('Name: ' + v('name') + '\nEmail: ' + v('email') + '\n' + details() + '\n' + v('message'));
	}
	function say(text, ok) { msg.textContent = text; msg.className = 'msg ' + (ok ? 'ok' : 'err'); }
	function addLink(text, href) {
		var a = document.createElement('a');
		a.href = href; a.textContent = text;
		if (href.indexOf('http') === 0) { a.target = '_blank'; a.rel = 'noopener'; }
		msg.appendChild(document.createTextNode(' ')); msg.appendChild(a);
	}
	// Signed load time (the receiver rejects forms sent within 5 seconds) and the Cloudflare spam check.
	function getStamp() {
		return fetch(url + '?action=start').then(function (r) { return r.json(); }).then(function (j) { if (j && j.ok) stamp = { ts: j.ts, sig: j.sig }; }).catch(function () {});
	}
	function boot() {
		if (booted) return;
		booted = true;
		getStamp();
		window.wkTurnstile = function () {
			widget = window.turnstile.render(form.querySelector('.ts'), {
				sitekey: form.dataset.sitekey, appearance: 'interaction-only', action: 'contact',
				callback: function (t) { human = t; blocked = false; },
				'expired-callback': function () { human = ''; },
				'error-callback': function () { human = ''; blocked = true; return true; }
			});
		};
		var s = document.createElement('script');
		s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=wkTurnstile';
		s.async = true;
		s.onerror = function () { blocked = true; };
		document.head.appendChild(s);
	}
	boot();
	function waitHuman() {
		var t0 = Date.now();
		return new Promise(function (done, fail) {
			(function check() {
				if (human) return done();
				if (blocked || Date.now() - t0 > 10000) return fail(new Error('captcha'));
				setTimeout(check, 200);
			})();
		});
	}
	form.addEventListener('submit', function (e) {
		e.preventDefault();
		if (e.submitter && e.submitter.value === 'whatsapp') return open(waLink(), '_blank', 'noopener');
		if (sendBtn.disabled) return;
		sendBtn.disabled = true;
		label.textContent = 'Sending...';
		msg.textContent = '';
		waitHuman().then(function () { return stamp || getStamp(); }).then(function () {
			var ctl = new AbortController();
			var timer = setTimeout(function () { ctl.abort(); }, 20000);
			return fetch(url, {
				method: 'POST',
				headers: { 'Content-Type': 'text/plain;charset=utf-8' },
				signal: ctl.signal,
				body: JSON.stringify({
					token: form.dataset.token, company_url: v('company_url'), cf: human,
					ts: stamp ? stamp.ts : '', sig: stamp ? stamp.sig : '',
					name: v('name'), email: v('email'), phone: '', subject: v('topic'),
					message: details() + v('message'), page: location.origin + location.pathname
				})
			}).then(function (r) { clearTimeout(timer); return r.json(); });
		}).then(function (j) {
			if (!j || !j.ok) throw new Error((j && j.error) || 'server');
			var first = v('name').split(' ')[0];
			form.reset();
			say('Thanks ' + first + '! Your message is in. I will reply by email, usually within 24 hours.', true);
		}).catch(function (err) {
			var known = ERRORS[err.message];
			say(known || 'Sorry, your message could not be sent right now.', false);
			if (err.message !== 'too_fast' && err.message !== 'missing_fields') {
				addLink('Send it by email', mailLink());
				addLink('or on WhatsApp', waLink());
			}
		}).then(function () {
			sendBtn.disabled = false;
			label.textContent = 'Send message';
			human = '';
			if (widget !== null && window.turnstile) { blocked = false; window.turnstile.reset(widget); }
		});
	});
})();
