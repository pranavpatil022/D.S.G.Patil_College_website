document.addEventListener('DOMContentLoaded', () => {
    const loader = document.getElementById('siteLoader');
    window.addEventListener('load', () => {
        if (loader) {
            loader.classList.add('hidden');
        }
    });

    const navToggle = document.getElementById('navToggle');
    const siteNav = document.getElementById('siteNav');
    if (navToggle && siteNav) {
        navToggle.addEventListener('click', () => {
            siteNav.classList.toggle('open');
        });
    }

    const slides = Array.from(document.querySelectorAll('.hero-slide'));
    const dotsWrap = document.getElementById('heroDots');
    if (slides.length > 1 && dotsWrap) {
        let currentIndex = 0;
        const dots = slides.map((_, index) => {
            const dot = document.createElement('button');
            if (index === 0) dot.classList.add('active');
            dot.addEventListener('click', () => showSlide(index));
            dotsWrap.appendChild(dot);
            return dot;
        });

        const showSlide = (index) => {
            slides[currentIndex].classList.remove('active');
            dots[currentIndex].classList.remove('active');
            currentIndex = index;
            slides[currentIndex].classList.add('active');
            dots[currentIndex].classList.add('active');
        };

        setInterval(() => {
            showSlide((currentIndex + 1) % slides.length);
        }, 5000);
    }

    const counters = document.querySelectorAll('.counter');
    const animateCounter = (counter) => {
        const target = Number(counter.dataset.target || 0);
        let current = 0;
        const step = Math.max(1, Math.ceil(target / 60));
        const update = () => {
            current += step;
            if (current >= target) {
                counter.textContent = target;
                return;
            }
            counter.textContent = current;
            requestAnimationFrame(update);
        };
        update();
    };

    const revealItems = document.querySelectorAll('.reveal-on-scroll');
    const revealObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                if (entry.target.classList.contains('stat-card')) {
                    const counter = entry.target.querySelector('.counter');
                    if (counter && !counter.dataset.animated) {
                        counter.dataset.animated = 'true';
                        animateCounter(counter);
                    }
                }
                revealObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.2 });

    revealItems.forEach((item) => revealObserver.observe(item));

    const lightbox = document.getElementById('lightbox');
    const lightboxImage = document.getElementById('lightboxImage');
    const lightboxCaption = document.getElementById('lightboxCaption');
    const lightboxClose = document.getElementById('lightboxClose');

    document.querySelectorAll('[data-lightbox-image]').forEach((trigger) => {
        trigger.addEventListener('click', () => {
            if (!lightbox || !lightboxImage || !lightboxCaption) return;
            lightboxImage.src = trigger.dataset.lightboxImage;
            lightboxCaption.textContent = trigger.dataset.lightboxCaption || '';
            lightbox.classList.add('open');
        });
    });

    const closeLightbox = () => lightbox && lightbox.classList.remove('open');
    if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
    if (lightbox) {
        lightbox.addEventListener('click', (event) => {
            if (event.target === lightbox) closeLightbox();
        });
    }

    setTimeout(() => {
        document.querySelectorAll('.flash-message').forEach((message) => {
            message.style.opacity = '0';
        });
    }, 3500);
});
