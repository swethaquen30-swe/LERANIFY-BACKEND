import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-211..238: Spike & recovery profile against read-only staging endpoints
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  stages: [
    { duration: '15s', target: 5 },
    { duration: '10s', target: 100 }, // spike
    { duration: '20s', target: 100 },
    { duration: '15s', target: 5 },   // recovery
    { duration: '20s', target: 5 },
    { duration: '10s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<2000'],
    http_req_failed: ['rate<0.05'],
  },
};

export default function () {
  const r = http.get(`${BASE}/ping.php`);
  check(r, { 'ping 200': (x) => x.status === 200 });
  sleep(0.5);
}
