import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-181..210: AI Quiz proxy timeout & worker-blocking benchmark (staging only)
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  vus: 5,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<2500'],
    http_req_failed: ['rate<0.05'],
  },
};

export default function () {
  const res = http.get(`${BASE}/get_quiz_subjects.php`, { timeout: '12s' });
  check(res, { 'quiz subjects responded': (r) => r.status === 200 || r.status === 500 });
  sleep(1);
}
