// Демо ИИ-менеджера ПортБетон: локальные сценарии, имитирующие нейросеть.
// В рабочей версии этот блок заменяется запросом к LLM API с базой знаний компании.

const RULES = [
  {
    keys: ['фундамент'],
    answer:
      'Для фундамента чаще всего берут <b>М200–М300</b>: М200 (В15) — для небольших построек и гаражей, от 4 200 ₽/м³; М300 (В22,5) — для дома, от 4 700 ₽/м³. Подскажите, что строите и примерный объём? Посчитаю точную стоимость с доставкой.'
  },
  {
    keys: ['цен', 'стоимост', 'сколько', 'прайс', 'прайс'],
    answer:
      'Актуальные цены: М100 — от 3 900 ₽/м³, М200 — от 4 200 ₽/м³, М300 — от 4 700 ₽/м³, М350 — от 5 100 ₽/м³. Точная цена зависит от объёма и марки. Назовите задачу — посчитаю за минуту.'
  },
  {
    keys: ['доставк', 'привезти', 'доставить'],
    answer:
      'Доставляем <b>от 3 часов</b> после подтверждения заявки, по городу и области. Стоимость зависит от расстояния и объёма — напишите адрес или район, посчитаю сразу. Есть и бетононасос до 100 м.'
  },
  {
    keys: ['скидк', 'акци', 'дешевл'],
    answer:
      'Да! На первый заказ — <b>скидка</b> и бесплатная консультация по подбору. Точный размер скидки зависит от объёма: чем больше кубов, тем выгоднее. Посчитать ваш вариант?'
  },
  {
    keys: ['м100', 'в7'],
    answer:
      '<b>М100 (В7,5)</b> — от 3 900 ₽/м³. Подходит для подготовки основания, подбетонки, заливки дорожек без нагрузки. Нужен такой или помочь с выбором марки?'
  },
  {
    keys: ['м200', 'в15'],
    answer:
      '<b>М200 (В15)</b> — от 4 200 ₽/м³. Самый ходовой для стяжек, отмосток и фундаментов небольших построек. Сколько кубов планируете?'
  },
  {
    keys: ['м300', 'в22'],
    answer:
      '<b>М300 (В22,5)</b> — от 4 700 ₽/м³. Оптимален для ленточных и плитных фундаментов дома. Скажите объём и район доставки — посчитаю итог с доставкой.'
  },
  {
    keys: ['м350', 'в25'],
    answer:
      '<b>М350 (В25)</b> — от 5 100 ₽/м³. Берут для монолитных домов и нагруженных конструкций. Подскажите задачу — подтвержу, что марка подходит, и посчитаю стоимость.'
  },
  {
    keys: ['насос'],
    answer:
      'Бетононасос есть — подача <b>до 100 м</b>, стоимость считается от расстояния и времени работы. Уточните адрес объекта, включу в расчёт сразу.'
  },
  {
    keys: ['оплат', 'наличк', 'карт', 'безнал', 'рассчит', 'расчет', 'счет'],
    answer:
      'Работаем и с физлицами, и с юрлицами: наличные, карта, безнал с документами. Оставьте телефон — выставлю счёт или забронирую объём под вашу дату.'
  },
  {
    keys: ['привет', 'здравств', 'добрый'],
    answer:
      'Здравствуйте! Рада видеть. Что подбираем: бетон для фундамента, стяжку или другое?'
  }
];

const FALLBACKS = [
  'Хороший вопрос! Уточню у производства и вернусь с точным ответом. А пока подскажите: какая марка интересует и сколько кубов нужно?',
  'По этому пункту лучше зафиксировать детали заявкой — оставьте телефон, я перезвоню в течение 15 минут и всё посчитаю. А по ценам и доставке отвечаю сразу, спрашивайте.',
  'Поняла. Чтобы подсказать точно: что строим, какой объём и куда доставлять? От этого зависит и марка, и итоговая цена.'
];

const LEAD_OFFER =
  'Давайте зафиксируем расчёт: оставьте <b>имя и телефон</b> — я перезвоню в течение 15 минут, подтвержу цену и забронирую машину под вашу дату. Или нажмите кнопку ниже. ↓';

const log = document.getElementById('chatLog');
const form = document.getElementById('chatForm');
const input = document.getElementById('chatInput');
const chips = document.getElementById('chips');
let userTurns = 0;
let fallbackIdx = 0;
let leadOffered = false;

function addMsg(html, who) {
  const el = document.createElement('div');
  el.className = 'msg msg--' + who;
  el.innerHTML = html;
  log.appendChild(el);
  log.scrollTop = log.scrollHeight;
  return el;
}

function showTyping() {
  const t = document.createElement('div');
  t.className = 'typing';
  t.setAttribute('aria-label', 'Менеджер печатает');
  t.innerHTML = '<i></i><i></i><i></i>';
  log.appendChild(t);
  log.scrollTop = log.scrollHeight;
  return t;
}

function pickAnswer(text) {
  const t = text.toLowerCase();
  for (const rule of RULES) {
    if (rule.keys.some(k => t.includes(k))) return rule.answer;
  }
  const a = FALLBACKS[fallbackIdx % FALLBACKS.length];
  fallbackIdx++;
  return a;
}

function maybeOfferLead() {
  if (!leadOffered && userTurns >= 3) {
    leadOffered = true;
    const t = showTyping();
    setTimeout(() => {
      t.remove();
      const m = addMsg(LEAD_OFFER, 'bot');
      const btn = document.createElement('button');
      btn.className = 'chip';
      btn.style.marginTop = '8px';
      btn.textContent = 'Оставить заявку';
      btn.setAttribute('data-open-modal', '');
      btn.addEventListener('click', openModal);
      m.appendChild(document.createElement('br'));
      m.appendChild(btn);
    }, 1100);
  }
}

function handleUser(text) {
  const clean = text.trim();
  if (!clean) return;
  addMsg(clean.replace(/</g, '&lt;'), 'user');
  input.value = '';
  userTurns++;
  const t = showTyping();
  const answer = pickAnswer(clean);
  const delay = 900 + Math.min(clean.length * 20, 900);
  setTimeout(() => {
    t.remove();
    addMsg(answer, 'bot');
    maybeOfferLead();
  }, delay);
}

form.addEventListener('submit', e => {
  e.preventDefault();
  handleUser(input.value);
});

chips.addEventListener('click', e => {
  const chip = e.target.closest('.chip');
  if (!chip || !chip.dataset.q) return;
  handleUser(chip.dataset.q);
});

/* ---------- prices from data file (demo of Google Sheet sync) ---------- */
fetch('./data/prices.json')
  .then(r => (r.ok ? r.json() : Promise.reject(r.status)))
  .then(data => {
    const grid = document.getElementById('catalogGrid');
    if (grid && Array.isArray(data.catalog)) {
      grid.innerHTML = data.catalog.map(c => `
        <div class="card">
          <span class="card-tag">${c.tag}</span>
          <div class="card-name">${c.name}</div>
          <p class="card-desc">${c.desc}</p>
          <div class="card-price">${c.price}</div>
        </div>`).join('');
    }
    const rows = document.getElementById('priceRows');
    if (rows && Array.isArray(data.prices)) {
      rows.innerHTML = data.prices.map(p => `
        <tr><td>${p.grade}</td><td>${p.use}</td><td>${p.price}</td></tr>`).join('');
    }
  })
  .catch(() => { /* офлайн-режим: остаются встроенные статичные цены */ });

/* ---------- lead modal ---------- */
const modal = document.getElementById('modal');
const leadForm = document.getElementById('leadForm');
const leadSuccess = document.getElementById('leadSuccess');
const leadError = document.getElementById('leadError');

function openModal() {
  modal.classList.add('open');
  document.getElementById('leadName').focus();
}
function closeModal() {
  modal.classList.remove('open');
  leadError.textContent = '';
}

document.querySelectorAll('[data-open-modal]').forEach(b =>
  b.addEventListener('click', openModal)
);
document.getElementById('modalClose').addEventListener('click', closeModal);
modal.addEventListener('click', e => {
  if (e.target === modal) closeModal();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && modal.classList.contains('open')) closeModal();
});

leadForm.addEventListener('submit', e => {
  e.preventDefault();
  const name = document.getElementById('leadName').value.trim();
  const phone = document.getElementById('leadPhone').value.replace(/\D/g, '');
  if (name.length < 2) {
    leadError.textContent = 'Пожалуйста, укажите имя.';
    return;
  }
  if (phone.length < 10) {
    leadError.textContent = 'Введите телефон полностью (не менее 10 цифр).';
    return;
  }
  leadError.textContent = '';
  leadForm.style.display = 'none';
  leadSuccess.style.display = 'block';
  setTimeout(() => {
    closeModal();
    setTimeout(() => {
      leadForm.style.display = '';
      leadSuccess.style.display = 'none';
      leadForm.reset();
    }, 300);
  }, 2600);
});
