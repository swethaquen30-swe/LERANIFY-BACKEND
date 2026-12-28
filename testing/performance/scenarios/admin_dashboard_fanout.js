import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-033..056: Compare 7-request AdminHomePage fan-out vs single get_admin_dashboard_stats.php
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  vus: 10,
  duration: '45s',
  thresholds: {
    http_req_duration: ['p(95)<1200'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const responses = http.batch([
    ['GET', `${BASE}/get_total_students.php`],
    ['GET', `${BASE}/get_total_staff.php`],
    ['GET', `${BASE}/get_total_events.php`],
    ['GET', `${BASE}/get_overall_attendance.php`],
    ['POST', `${BASE}/get_users.php`, '{}', { headers: { 'Content-Type': 'application/json' } }],
    ['GET', `${BASE}/get_announcements.php?role=`],
    ['GET', `${BASE}/get_events.php`],
  ]);
  responses.forEach((r) => check(r, { 'fanout 200': (x) => x.status === 200 }));
  sleep(1);
}
