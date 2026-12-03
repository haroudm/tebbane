/* Widget dynamique — heure d'Alger, calendriers grégorien + hégirien (tabulaire),
   et compte à rebours approximatif vers le prochain événement islamique. */
(function () {
  'use strict';

  var TZ = 'Africa/Algiers';

  /* ─────────── Calendrier hégirien tabulaire (civil, cycle de 30 ans) ─────────── */

  function gregorianToJdn(y, m, d) {
    return Math.floor((1461 * (y + 4800 + Math.floor((m - 14) / 12))) / 4) +
      Math.floor((367 * (m - 2 - 12 * Math.floor((m - 14) / 12))) / 12) -
      Math.floor((3 * Math.floor((y + 4900 + Math.floor((m - 14) / 12)) / 100)) / 4) +
      d - 32075;
  }

  var HIJRI_EPOCH = 1948440; // JDN du 1er Mouharram 1 AH (19 juillet 622, proleptique grégorien)
  var LEAP = [2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29];

  function isLeapHijri(y) {
    return LEAP.indexOf(((y - 1) % 30) + 1) !== -1;
  }

  function hijriMonthLen(m, y) {
    if (m <= 11) return (m % 2 === 1) ? 30 : 29;
    return isLeapHijri(y) ? 30 : 29; // Dhou al-Hijja
  }

  function hijriToJdn(y, m, d) {
    var days = (y - 1) * 354 + Math.floor((3 + 11 * y) / 30);
    for (var i = 1; i < m; i++) days += hijriMonthLen(i, y);
    return HIJRI_EPOCH - 1 + days + d;
  }

  function jdnToHijri(jdn) {
    var days = jdn - HIJRI_EPOCH;
    var y = Math.floor((30 * days + 10646) / 10631);
    var rest = days - ((y - 1) * 354 + Math.floor((3 + 11 * y) / 30));
    var m = 1;
    while (m <= 12 && rest >= hijriMonthLen(m, y)) {
      rest -= hijriMonthLen(m, y);
      m++;
    }
    return { y: y, m: m, d: rest + 1 };
  }

  var HIJRI_MONTHS_FR = ['Mouharram', 'Safar', 'Rabîʿ al-Awwal', 'Rabîʿ al-Âkhir',
    'Joumâda al-Oula', 'Joumâda al-Âkhira', 'Rajab', 'Chaʿbân',
    'Ramadan', 'Chawwâl', 'Dhou al-Qaʿda', 'Dhou al-Hijja'];
  var HIJRI_MONTHS_AR = ['محرّم', 'صفر', 'ربيع الأول', 'ربيع الآخر',
    'جمادى الأولى', 'جمادى الآخرة', 'رجب', 'شعبان',
    'رمضان', 'شوّال', 'ذو القعدة', 'ذو الحجة'];

  var AR_DIGITS = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
  function ar(s) {
    return String(s).replace(/[0-9]/g, function (d) { return AR_DIGITS[+d]; });
  }

  /* ─────────── Événements islamiques (dates hégiriennes) ─────────── */

  var EVENTS = [
    { fr: 'Hijra (Nouvel An hégirien)', ar: 'رأس السنة الهجرية', m: 1, d: 1, url: '/munasabat-islamiyya/ras-assana-al-hijriyya/' },
    { fr: 'Mawlid (naissance du Prophète)', ar: 'المولد النبوي', m: 3, d: 12, url: '/munasabat-islamiyya/mawlid/' },
    { fr: 'Isrâʾ et Miʿrâj', ar: 'الإسراء والمعراج', m: 7, d: 27, url: '/munasabat-islamiyya/isra-wal-miraj/' },
    { fr: 'Mi-Chaʿbân (Nisf Chaʿbân)', ar: 'ليلة النصف من شعبان', m: 8, d: 15 },
    { fr: 'Début du Ramadan', ar: 'بداية رمضان', m: 9, d: 1, url: '/munasabat-islamiyya/ramadan/' },
    { fr: 'Aïd al-Fitr', ar: 'عيد الفطر', m: 10, d: 1, url: '/munasabat-islamiyya/eid-al-fitr/' },
    { fr: 'Jour de ʿArafah', ar: 'يوم عرفة', m: 12, d: 9 },
    { fr: 'Aïd al-Adha', ar: 'عيد الأضحى', m: 12, d: 10, url: '/munasabat-islamiyya/eid-al-adha/' }
  ];

  function nextEvent(jdn, hijri) {
    var best = null;
    EVENTS.forEach(function (ev) {
      [hijri.y, hijri.y + 1].forEach(function (year) {
        var days = hijriToJdn(year, ev.m, ev.d) - jdn;
        if (days >= 0 && (best === null || days < best.days)) {
          best = { ev: ev, days: days, year: year };
        }
      });
    });
    return best;
  }

  function countdownFr(n) {
    if (n === 0) return "aujourd'hui";
    if (n === 1) return 'demain';
    return 'dans ' + n + ' jour' + (n > 1 ? 's' : '');
  }

  function countdownAr(n) {
    if (n === 0) return 'اليوم';
    if (n === 1) return 'غدًا';
    if (n === 2) return 'بعد يومين إن شاء الله';
    if (n >= 3 && n <= 10) return 'بعد ' + ar(n) + ' أيام إن شاء الله';
    return 'بعد ' + ar(n) + ' يومًا إن شاء الله';
  }

  /* ─────────── Rendu ─────────── */

  function algiersYmd(now) {
    var parts = {};
    new Intl.DateTimeFormat('en-GB', {
      timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit'
    }).formatToParts(now).forEach(function (p) {
      if (p.type !== 'literal') parts[p.type] = p.value;
    });
    return { y: +parts.year, m: +parts.month, d: +parts.day };
  }

  function el(id) { return document.getElementById(id); }

  function tick() {
    var now = new Date();
    var ymd = algiersYmd(now);

    // Horloge d'Alger
    var clock = new Intl.DateTimeFormat('fr-FR', {
      timeZone: TZ, hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
    }).format(now);
    if (el('wid-clock')) el('wid-clock').textContent = clock;

    // Date grégorienne
    if (el('wid-greg-fr')) el('wid-greg-fr').textContent =
      new Intl.DateTimeFormat('fr-FR', { timeZone: TZ, weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(now);
    if (el('wid-greg-ar')) el('wid-greg-ar').textContent =
      new Intl.DateTimeFormat('ar-DZ', { timeZone: TZ, weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(now);

    // Date hégirienne (tabulaire)
    var jdn = gregorianToJdn(ymd.y, ymd.m, ymd.d);
    var h = jdnToHijri(jdn);
    if (el('wid-hijri-fr')) el('wid-hijri-fr').textContent =
      h.d + ' ' + HIJRI_MONTHS_FR[h.m - 1] + ' ' + h.y + ' AH';
    if (el('wid-hijri-ar')) el('wid-hijri-ar').textContent =
      ar(h.d) + ' ' + HIJRI_MONTHS_AR[h.m - 1] + ' ' + ar(h.y) + ' هـ';

    // Prochain événement + compte à rebours
    var next = nextEvent(jdn, h);
    if (next) {
      var ev = next.ev;
      var hijriDateFr = ev.d + ' ' + HIJRI_MONTHS_FR[ev.m - 1] + ' ' + next.year;
      var hijriDateAr = ar(ev.d) + ' ' + HIJRI_MONTHS_AR[ev.m - 1] + ' ' + ar(next.year);
      if (el('wid-cd-fr')) {
        var cdFr = ev.fr;
        if (ev.url) cdFr = '<a href="' + ev.url + '">' + ev.fr + '</a>';
        el('wid-cd-fr').innerHTML = cdFr + ' — ' + countdownFr(next.days);
      }
      if (el('wid-cd-ar')) {
        var cdAr = ev.ar;
        if (ev.url) cdAr = '<a href="' + ev.url + '">' + ev.ar + '</a>';
        el('wid-cd-ar').innerHTML = cdAr + ' — ' + countdownAr(next.days);
      }
      if (el('wid-cd-date-fr')) el('wid-cd-date-fr').textContent = hijriDateFr;
      if (el('wid-cd-date-ar')) el('wid-cd-date-ar').textContent = hijriDateAr;
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    tick();
    setInterval(tick, 1000);
  });
})();
