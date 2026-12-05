/* Regression tests for the actual public booking wizard; no browser, network or credentials.
 * Run from repository root: node scripts/tests/test_same_day_booking.js
 */
'use strict';

async function runBookingTests(source, evaluate, assert) {
  function equal(a, b, label) { assert(a === b, label + ': expected ' + b + ', got ' + a); }
  async function flush() { for (var i = 0; i < 32; i++) await Promise.resolve(); }
  function element() {
    var html = '';
    return {
      children: [], events: {}, style: {}, dataset: {}, hidden: false, disabled: false, textContent: '',
      value: '', options: [], checked: false,
      classList: { add: function () {}, remove: function () {}, toggle: function () {} },
      appendChild: function (child) { this.children.push(child); },
      querySelector: function () { if (!this.input) this.input = element(); return this.input; },
      querySelectorAll: function () { return []; },
      addEventListener: function (name, fn) { this.events[name] = fn; },
      getBoundingClientRect: function () { return { top: 0 }; },
      remove: function () {},
      set innerHTML(value) { html = value; this.children = []; },
      get innerHTML() { return html; }
    };
  }
  async function setup(instant, result) {
    var clock = Date.parse(instant);
    class FixedDate extends Date {
      constructor(...args) { super(...(args.length ? args : [clock])); }
      static now() { return clock; }
    }
    var elements = {}, requests = [], pending = [];
    function get(id) { return elements[id] || (elements[id] = element()); }
    var document = {
      getElementById: get, querySelectorAll: function () { return []; },
      querySelector: function () { return null; }, createElement: element
    };
    var window = {
      location: { search: '?service=urgent-care', hostname: 'staging.drfarahvipurgentcare.com' },
      scrollTo: function () {}, scrollY: 0
    };
    var searchParams = function () { this.get = function (k) { return k === 'service' ? 'urgent-care' : null; }; };
    function response(status, data) {
      return { status: status, ok: status >= 200 && status < 300,
        json: function () { return Promise.resolve(data); } };
    }
    function fetch(url) {
      requests.push(url);
      if (url.endsWith('/services')) return Promise.resolve(response(200, {
        services: [{ code: 'urgent-care', name: 'Urgent care', duration_minutes: 30 }]
      }));
      if (url.includes('/availability?')) {
        if (result === 'deferred') return new Promise(function (resolve) { pending.push(resolve); });
        return Promise.resolve(result === 'error' ? response(503, {}) : response(200, { slots: result }));
      }
      if (url.endsWith('/appointments')) return Promise.resolve(response(409, { detail: 'Slot is no longer available' }));
      throw Error('Unexpected request: ' + url);
    }
    evaluate(source, { window, document, location: window.location, Date: FixedDate,
      Intl, URLSearchParams: searchParams, fetch, console: { log: function () {} } });
    await flush();
    function next() { get('bookingForm').events.click({ target: { closest: function (selector) {
      return selector === '[data-next]' ? {} : null;
    } } }); }
    function back() { get('bookingForm').events.click({ target: { closest: function (selector) {
      return selector === '[data-back]' ? {} : null;
    } } }); }
    next();
    await flush();
    return { get, requests, pending, response, next, back, advance: function (ms) { clock += ms; },
      submit: function () { get('bookingForm').events.submit({ preventDefault: function () {} }); } };
  }
  function slot(s) { return { starts_at: s, ends_at: new Date(Date.parse(s) + 1800000).toISOString() }; }
  var results = [];
  var x = await setup('2026-12-07T01:00:00Z', []);
  assert(x.requests[1].includes('start_date=2026-12-06&end_date=2026-12-19'), 'LA date must be Sunday, not UTC Monday; 14 dates inclusive');
  equal(x.get('slotsError').style.display, 'block', 'empty availability');
  equal(x.get('toStep3').disabled, true, 'empty availability disabled');
  results.push('LA date at UTC rollover and empty range');

  x = await setup('2026-03-08T07:30:00Z', []);
  assert(x.requests[1].includes('start_date=2026-03-07&end_date=2026-03-20'), 'spring DST/calendar-day arithmetic');
  x = await setup('2026-11-01T06:30:00Z', []);
  assert(x.requests[1].includes('start_date=2026-10-31&end_date=2026-11-13'), 'fall DST/calendar-day arithmetic');
  results.push('spring and fall DST boundary');

  x = await setup('2026-12-07T18:00:00Z', [
    slot('2026-12-07T17:45:00Z'), slot('2026-12-07T18:15:00Z'), slot('2026-12-08T17:00:00Z')
  ]);
  assert(x.requests[1].includes('start_date=2026-12-07&end_date=2026-12-20'), 'today requested');
  var area = x.get('slotsArea');
  equal(area.children.length, 4, 'two headings and grids');
  assert(area.children[0].textContent.startsWith('Today'), 'same-day header');
  equal(area.children[1].children.length, 1, 'elapsed slot excluded');
  equal(x.get('sameDayNotice').hidden, true, 'today available');
  area.children[1].children[0].events.click();
  equal(x.get('toStep3').disabled, false, 'future same-day slot selectable');
  x.submit(); await flush();
  assert(x.get('slotRefreshNotice').textContent.includes('no longer available'), '409 visible in step 2');
  equal(x.get('toStep3').disabled, true, '409 resets selection');
  equal(x.requests.filter(u => u.includes('/availability?')).length, 2, '409 refreshes slots');
  results.push('selectable same-day slots, past-slot filtering, 409 recovery');

  x = await setup('2026-12-07T18:00:00Z', [slot('2026-12-08T17:00:00Z')]);
  equal(x.get('sameDayNotice').hidden, false, 'call fallback when today unavailable');
  assert(!x.get('slotsArea').children[0].textContent.startsWith('Today'), 'tomorrow not labeled today');
  results.push('same-day empty with future slots');

  x = await setup('2026-12-07T18:00:00Z', 'error');
  equal(x.get('slotsError').style.display, 'block', 'error visible');
  assert(x.get('slotsErrorText').textContent.includes('could not load'), 'distinguish API error');
  results.push('API failure fallback');

  x = await setup('2026-12-07T18:00:00Z', [slot('2026-12-07T18:15:00Z')]);
  x.advance(16 * 60000);
  x.get('slotsArea').children[1].children[0].events.click(); await flush();
  equal(x.get('toStep3').disabled, true, 'cannot select newly elapsed slot');
  assert(x.get('slotRefreshNotice').textContent.includes('has passed'), 'elapsed-slot recovery notice');
  results.push('elapsed slot while patient waits');

  x = await setup('2026-12-07T18:00:00Z', 'deferred');
  equal(x.pending.length, 1, 'first request pending');
  x.back(); x.next(); await flush();
  equal(x.pending.length, 2, 'second request pending');
  x.pending[1](x.response(200, { slots: [slot('2026-12-07T19:00:00Z')] })); await flush();
  x.pending[0](x.response(200, { slots: [] })); await flush();
  equal(x.get('slotsArea').children.length, 2, 'stale response cannot overwrite current');
  equal(x.get('sameDayNotice').hidden, true, 'stale response cannot change notice');
  results.push('stale availability response ignored');

  return results;
}

module.exports = { runBookingTests };
if (require.main === module) {
  const fs = require('node:fs');
  const vm = require('node:vm');
  const assert = require('node:assert/strict');
  const path = require('node:path');
  const source = fs.readFileSync(path.join(__dirname, '../../frontend/booking.js'), 'utf8');
  runBookingTests(source, (src, context) => vm.runInNewContext(src, context), assert.ok)
    .then(results => {
      results.forEach(name => console.log('PASS ' + name));
      console.log('PASS same-day booking regression scenarios: ' + results.length);
    })
    .catch(error => { console.error(error); process.exitCode = 1; });
}
