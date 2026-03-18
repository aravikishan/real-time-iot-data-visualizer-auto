// Navigation Interactions
const navLinks = document.querySelectorAll('nav a');
navLinks.forEach(link => {
    link.addEventListener('click', function() {
        navLinks.forEach(l => l.classList.remove('active'));
        this.classList.add('active');
    });
});

// Smooth Scrolling
const smoothScroll = (target, duration) => {
    const targetPosition = target.getBoundingClientRect().top;
    const startPosition = window.pageYOffset;
    const distance = targetPosition;
    let startTime = null;

    const animation = currentTime => {
        if (startTime === null) startTime = currentTime;
        const timeElapsed = currentTime - startTime;
        const run = ease(timeElapsed, startPosition, distance, duration);
        window.scrollTo(0, run);
        if (timeElapsed < duration) requestAnimationFrame(animation);
    };

    const ease = (t, b, c, d) => {
        t /= d / 2;
        if (t < 1) return c / 2 * t * t + b;
        t--;
        return -c / 2 * (t * (t - 2) - 1) + b;
    };

    requestAnimationFrame(animation);
};

// Form Validation
const form = document.querySelector('form');
if (form) {
    form.addEventListener('submit', event => {
        const username = document.getElementById('username');
        const email = document.getElementById('email');
        if (!username.value || !email.value) {
            event.preventDefault();
            alert('Please fill in all fields.');
        }
    });
}

// Dynamic Content Loading
const loadData = (url, elementId) => {
    fetch(url)
        .then(response => response.json())
        .then(data => {
            const element = document.getElementById(elementId);
            data.forEach(item => {
                const div = document.createElement('div');
                div.textContent = JSON.stringify(item);
                element.appendChild(div);
            });
        });
};

// Example usage
loadData('/api/devices', 'devices-list');
loadData('/api/alerts', 'alerts-list');