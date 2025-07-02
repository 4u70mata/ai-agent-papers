// Smooth scrolling for navigation links
document.querySelectorAll('header nav ul li a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();

        const targetId = this.getAttribute('href');
        const targetElement = document.querySelector(targetId);

        if (targetElement) {
            window.scrollTo({
                top: targetElement.offsetTop - 70, // Adjust offset if you have a fixed header
                behavior: 'smooth'
            });
        }
    });
});

// Basic animation for sections on scroll (optional)
const sections = document.querySelectorAll('section');

const revealSection = (entries, observer) => {
    const [entry] = entries;

    if (!entry.isIntersecting) return;

    entry.target.style.opacity = 1;
    entry.target.style.transform = 'translateY(0)';
    // observer.unobserve(entry.target); // Optional: stop observing after animation
};

const sectionObserver = new IntersectionObserver(revealSection, {
    root: null,
    threshold: 0.15, // Trigger when 15% of the section is visible
});

sections.forEach(section => {
    section.style.opacity = 0; // Initially hide sections
    section.style.transform = 'translateY(20px)'; // Move them down slightly
    section.style.transition = 'opacity 0.5s ease-out, transform 0.5s ease-out';
    sectionObserver.observe(section);
});

// Ensure the hero section is visible on load without animation delay
const heroSection = document.getElementById('hero');
if (heroSection) {
    heroSection.style.opacity = 1;
    heroSection.style.transform = 'translateY(0)';
}
