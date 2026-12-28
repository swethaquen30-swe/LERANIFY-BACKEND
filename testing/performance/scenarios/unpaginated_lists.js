import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-057..092: Unpaginated list endpoints scaling check (isolated staging ONLY)
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  vus: 10,
  duration: '45s',
  thresholds: {
    http_req_duration: ['p(95)<1000'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const batch = http.batch([
    ['POST', `${BASE}/get_users.php`, '{}', { headers: { 'Content-Type': 'application/json' } }],
    ['GET', `${BASE}/get_announcements.php?role=`],
    ['GET', `${BASE}/get_events.php`],
    ['GET', `${BASE}/get_fees.php?status=`],
    ['GET', `${BASE}/get_study_materials.php?class_name=10-A&subject=All`],
    ['GET', `${BASE}/get_students_for_attendance.php?class_name=10-A`],
  ]);
  batch.forEach((r) => check(r, { 'list 200': (x) => x.status === 200 }));
  sleep(1);
}
