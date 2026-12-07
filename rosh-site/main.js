document.documentElement.classList.add('js-menu');
const menu = document.querySelector('.menu');
const navigation = document.querySelector('#navigation');
const setMenu = (open) => {
  navigation.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
};
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') === 'false'));
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  }
});

const form = document.querySelector('#enquiry');
if (form) {
  form.hidden = false;
  const selection = new URLSearchParams(location.search).get('service');
  const serviceField = form.elements.service;
  if ([...serviceField.options].some(option => option.value === selection)) {
    serviceField.value = selection;
  }

  const submit = form.querySelector('button[type=submit]');
  const status = form.querySelector('[role=status]');
  const fallback = form.querySelector('.draft-link');
  let online = false;
  fetch('/api/enquiry').then(response => response.ok ? response.json() : null)
    .then(data => {
      if (data?.enabled === true) {
        online = true;
        submit.firstChild.textContent = 'Send enquiry ';
      }
    }).catch(() => {});

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    const service = serviceField.selectedOptions[0].textContent;
    const subject = encodeURIComponent('Website enquiry: ' + service);
    const lines = [
      'Name: ' + data.name, 'Reply email: ' + data.email, 'Service: ' + service,
      'Site postcode: ' + (data.postcode || 'Not supplied'), '', data.message
    ];
    fallback.href = 'mailto:info@roshworkforceservices.co.uk?cc=roshworkforceservices%40gmail.com&subject=' + subject + '&body=' + encodeURIComponent(lines.join('\r\n'));
    fallback.hidden = true;
    if (!online) {
      fallback.hidden = false;
      status.textContent = 'Your email draft is ready. Send it from your email app.';
      window.location.href = fallback.href;
      return;
    }

    submit.disabled = true;
    status.textContent = 'Sending your enquiry…';
    try {
      const response = await fetch('/api/enquiry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      });
      const result = await response.json();
      if (!response.ok || result.sent !== true) {
        fallback.hidden = false;
        status.textContent = result.error || 'We couldn’t confirm delivery. You can open an email draft below.';
        return;
      }
      status.textContent = 'Your enquiry was sent. Thank you.';
      form.reset();
      if (selection && [...serviceField.options].some(option => option.value === selection)) {
        serviceField.value = selection;
      }
    } catch {
      fallback.hidden = false;
      status.textContent = 'We couldn’t confirm delivery. You can open an email draft below.';
    } finally {
      submit.disabled = false;
    }
  });
}
