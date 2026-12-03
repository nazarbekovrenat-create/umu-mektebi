const API = '/api/v1';

// Barcha so'rovlar cookie bilan ketadi; token JavaScript'ga umuman ko'rinmaydi.
async function api(path, { method = 'GET', body = null } = {}) {
  const res = await fetch(API + path, {
    method,
    credentials: 'same-origin',
    headers: body !== null ? { 'Content-Type': 'application/json' } : {},
    body: body !== null ? JSON.stringify(body) : undefined,
  });
  let data = null;
  try { data = await res.json(); } catch {}
  if (!res.ok) {
    const d = data && data.detail;
    const err = new Error(
      typeof d === 'string' ? d : Array.isArray(d) ? d.map(x => x.msg).join('; ') : 'Xatolik'
    );
    err.status = res.status;
    throw err;
  }
  return data;
}

// innerHTML ga qo'yiladigan har qanday ma'lumot shu orqali o'tsin (XSS himoyasi)
const esc = s => String(s ?? '').replace(/[&<>"']/g,
  c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Ko'p tilli maydon: tanlangan til bo'lmasa uz, keyin en
const tr = (obj, lang) => (obj && (obj[lang] || obj.uz || obj.en)) || '';
