import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-127..154: Attendance transaction benchmark (requires PERF_ALLOW_WRITES=true on staging ONLY)
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');
const ALLOW_WRITES = __ENV.PERF_ALLOW_WRITES === 'true';

export const options = {
  vus: 5,
  iterations: 20,
  thresholds: {
    http_req_duration: ['p(95)<1500'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const readRes = http.get(`${BASE}/get_students_for_attendance.php?class_name=10-A`);
  check(readRes, { 'roster 200': (r) => r.status === 200 });
  if (ALLOW_WRITES) {
    const payload = JSON.stringify({
      staff_id: Number(__ENV.PERF_TEST_STAFF_ID || 9101),
      class_name: '10-A',
      attendance_date: '2026-01-15',
      attendance: [{ student_id: Number(__ENV.PERF_TEST_USER_ID || 9201), status: 'P' }],
    });
    const writeRes = http.post(`${BASE}/submit_attendance.php`, payload, { headers: { 'Content-Type': 'application/json' } });
    check(writeRes, { 'submit 200': (r) => r.status === 200 });
  }
  sleep(1);
}
