document.addEventListener('DOMContentLoaded', () => {
    const toggle = document.querySelector('[data-nav-toggle]');
    const nav = document.querySelector('[data-nav]');

    if (toggle && nav) {
        toggle.addEventListener('click', () => {
            const expanded = toggle.getAttribute('aria-expanded') === 'true';
            toggle.setAttribute('aria-expanded', String(!expanded));
            nav.classList.toggle('is-open', !expanded);
        });
    }

    const presetButtons = document.querySelectorAll('.preset-btn[data-amount]');
    const amountInput = document.querySelector('input[name="amount"]');

    if (presetButtons.length && amountInput) {
        presetButtons.forEach((btn) => {
            btn.addEventListener('click', () => {
                presetButtons.forEach((b) => b.classList.remove('is-selected'));
                btn.classList.add('is-selected');
                amountInput.value = btn.dataset.amount;
                amountInput.focus();
            });
        });
    }
});
