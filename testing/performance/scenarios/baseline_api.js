import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-001..032: Baseline read-only API latency & throughput (staging only)
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  stages: [
    { duration: '15s', target: 10 },
    { duration: '30s', target: 25 },
    { duration: '15s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const r1 = http.get(`${BASE}/ping.php`);
  check(r1, { 'ping 200': (r) => r.status === 200 });

  const r2 = http.get(`${BASE}/get_total_students.php`);
  check(r2, { 'students count 200': (r) => r.status === 200 });

  const r3 = http.get(`${BASE}/get_overall_attendance.php`);
  check(r3, { 'overall attendance 200': (r) => r.status === 200 });
  sleep(1);
}
