import diagram from '../../site/assets/E-01.svg';
import map from '../../site/assets/atlas-land.svg';

export default { title: 'Энциклопедия/Компоненты' };
const images = { diagram, map };
function make(name, html, action) {
  return { name, render() {
    const host = document.createElement('main');
    host.className = 'specimen';
    host.innerHTML = html;
    for (const img of host.querySelectorAll('img[data-img]')) img.src = images[img.dataset.img];
    if (action === 'open') host.querySelector('[data-action]').onclick = () => host.querySelector('dialog').showModal();
    if (action === 'reveal') host.querySelector('[data-action]').onclick = e => {
      const answer = host.querySelector('[data-answer]');
      answer.hidden = !answer.hidden;
      e.currentTarget.setAttribute('aria-expanded', String(!answer.hidden));
      e.currentTarget.textContent = answer.hidden ? 'Показать ответ' : 'Скрыть ответ';
    };
    if (action === 'quiz') host.querySelector('form').onsubmit = e => {
      e.preventDefault();
      const correct = host.querySelector('select').value === 'correct';
      const feedback = host.querySelector('[role=status]');
      feedback.dataset.correct = String(correct);
      feedback.textContent = correct ? 'Верно. Сравниваем с лучшей доступной альтернативой.' : 'Попробуй ещё раз.';
    };
    return host;
  } };
}

export const Callout = make("Подсказки", "<div id=\"reading\"><aside class=\"callout callout-summary\"><strong>Коротко</strong><p>Альтернативная издержка — польза от лучшего варианта, от которого отказались.</p></aside><aside class=\"callout\"><strong>Ловушка</strong><p>Не складывай пользу от вариантов, которые нельзя выполнить одновременно.</p></aside></div>");
export const Reveal = make("Раскрытие ответа", "<div id=\"reading\"><details class=\"callout\"><summary>Остановись и ответь</summary><p>Какой ресурс ограничен, если свободны только три часа?</p><details class=\"callout\"><summary>Сверить ответ</summary><p>Ограничено время.</p></details></details></div>");
export const Term = make("Карточка термина", "<div id=\"reading\"><p>У свободного времени есть цена: <details><summary>Альтернативная издержка</summary><p>Ценность лучшего отклонённого варианта.</p><a href=\"https://niksoul1881.github.io/gumanitar/read/E-01.html\">Читать главу</a></details></p></div>");
export const Sidenote = make("Сноска", "<div id=\"reading\"><div class=\"sidenote-row\"><p>Источник помогает проверить, что именно было измерено.<sup>1</sup></p><aside class=\"sidenote-rail\"><small>1. У ряда есть единицы, частота наблюдения и методология.</small></aside></div></div>");
export const Figure = make("Иллюстрация и увеличение", "<div id=\"reading\"><figure class=\"reader-figure\"><img data-img=\"diagram\" width=\"640\" height=\"225\" alt=\"Схема альтернативной издержки\"><figcaption>Рис. 1. Как сравнивать реальные варианты.</figcaption><button type=\"button\" data-action=\"open\">Увеличить рисунок</button></figure><dialog><img data-img=\"diagram\" width=\"640\" height=\"225\" alt=\"Схема альтернативной издержки\"><form method=\"dialog\"><button type=\"submit\">Закрыть</button></form></dialog></div>", "open");
export const Chart = make("График и таблица", "<details class=\"chart-explorer\" open><summary>Исследовать данные графика</summary><p>Учебная фикстура. Значения условные.</p><svg class=\"data-plot\" viewBox=\"0 0 640 244\" role=\"img\" aria-label=\"Два условных наблюдения\"><path class=\"data-grid\" d=\"M65 220h510M65 40v180\"/><polyline class=\"data-series series-0\" points=\"70,155 575,75\"/></svg><details><summary>Таблица значений</summary><table><thead><tr><th scope=\"col\">Год</th><th scope=\"col\">Условное значение</th></tr></thead><tbody><tr><td>2000</td><td>12</td></tr><tr><td>2020</td><td>20</td></tr></tbody></table></details></details>");
export const Atlas = make("Карта", "<figure class=\"atlas-world\"><div id=\"atlas-map\"><img data-img=\"map\" width=\"720\" height=\"360\" alt=\"Контуры суши без государственных границ\"></div><figcaption>Фон Natural Earth. Образец карты без данных и границ.</figcaption></figure>");
export const Debate = make("Сравнение версий", "<div class=\"debate-compare\"><article class=\"debate-version\"><h2>Институты</h2><p>Правила меняют стимулы.</p><h3>Граница объяснения</h3><p>Недостаточно назвать правило, нужно показать механизм.</p></article><article class=\"debate-version\"><h2>География</h2><p>Расстояния и рельеф меняют издержки.</p><h3>Граница объяснения</h3><p>Сходный ландшафт не гарантирует сходное развитие.</p></article></div>");
export const Quiz = make("Квиз с проверкой", "<form class=\"chapter-quiz\"><fieldset><legend>Выбор</legend><p>Что сравнивают с выбранным вариантом?</p><label>Ответ <select required><option value=\"\">Выбрать</option><option value=\"correct\">Лучший отклонённый вариант</option><option value=\"wrong\">Все варианты вместе</option></select></label><button type=\"submit\">Проверить</button><p class=\"quiz-feedback\" role=\"status\"></p></fieldset></form>", "quiz");
export const Flashcard = make("Карточка повторения", "<article class=\"review-flashcard\"><h2>Что такое альтернативная издержка?</h2><button type=\"button\" aria-expanded=\"false\" data-action=\"reveal\">Показать ответ</button><div hidden data-answer><p>Ценность лучшей доступной альтернативы, которой ты не воспользовался.</p></div></article>", "reveal");
export const Progress = make("Кольцо прогресса", "<section><span class=\"area-progress-ring\" style=\"--completion:42%\" aria-hidden=\"true\">42%</span><p>Прочитано 13 из 31 главы.</p></section>");
export const Badge = make("Статусы доверия", "<p><span class=\"editorial-badge\" data-status=\"draft\">Черновик</span> <span class=\"editorial-badge\" data-status=\"checked\">Проверен</span> <span class=\"editorial-badge\" data-status=\"compared\">Сверен с текстом</span></p>");
export const LessonCard = make("Карточка главы", "<div id=\"topics\"><article><small>E-01 · Экономика · Черновик · 3 мин</small><h2>Выбор и альтернативные издержки</h2><a href=\"https://niksoul1881.github.io/gumanitar/read/E-01.html\">Открыть главу →</a></article></div>");
