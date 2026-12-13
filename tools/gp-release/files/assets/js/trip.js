for (const form of document.querySelectorAll('.trip-form')) {
  const button = form.querySelector('[type=submit]');
  if (!button) continue;
  const {endpoint, poi} = form.dataset;
  const text = form.querySelector('textarea'), status = form.querySelector('output');
  const key = 'sa-demo:' + poi;
  const tell = value => { status.textContent = value; };
  button.disabled = false;
  if (!endpoint) {
    try {
      const stored = JSON.parse(localStorage.getItem(key));
      if (stored) {
        text.value = stored.note;
        for (const radio of form.querySelectorAll('[type=radio]')) radio.checked = stored.votes[radio.name] === Number(radio.value);
        tell('نمونهٔ قبلی این مرورگر نمایش داده شد.');
      }
    } catch (_) {}
  }
  for (const field of form.querySelectorAll('fieldset')) {
    const reset = field.querySelector('button');
    reset.hidden = !field.querySelector(':checked');
    field.onchange = () => { reset.hidden = false; tell(''); };
    reset.onclick = () => {
      field.querySelector(':checked').checked = false;
      reset.hidden = true;
      tell('');
    };
  }
  async function send(fields) {
    const res = await fetch(endpoint, {method:'POST', cache:'no-store', body:new URLSearchParams({action:'sa_trip',poi,...fields})});
    const result = await res.json();
    if (typeof result.data !== 'string') throw new Error();
    return result;
  }
  form.onsubmit = async event => {
    event.preventDefault();
    const votes = {}, note = text.value.trim();
    for (const radio of form.querySelectorAll(':checked')) votes[radio.name] = Number(radio.value);
    const count = Object.keys(votes).length;
    if (!count && !note) return tell('لطفاً حداقل یک امتیاز بدید یا نظرتون رو بنویسید.');
    if (!endpoint) {
      try {
        localStorage.setItem(key, JSON.stringify({votes,note}));
        tell(`نمونه با ${count.toLocaleString('fa')} امتیاز در همین مرورگر ذخیره شد. چیزی به سایت ارسال نشد.`);
      } catch (_) { tell('انتخاب شما فقط در همین صفحه است؛ مرورگر اجازهٔ ذخیره نداد.'); }
      return;
    }
    button.disabled = true;
    tell('در حال ارسال…');
    try {
      const token = await send({step:'token'});
      if (!token.success) return tell(token.data);
      const result = await send({token:token.data, note, votes:JSON.stringify(votes), website:form.elements.website.value});
      tell(result.data);
      if (result.success) {
        for (const el of form.querySelectorAll('fieldset,textarea')) el.disabled = true;
        button.hidden = true;
      }
    } catch (_) { tell('ارسال تأیید نشد. ارتباط با سایت رو بررسی کنید.'); }
    finally { button.disabled = false; }
  };
}
