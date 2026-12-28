import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-093..126: Simulates Learnify 4-second chat polling (exposes 2x SHOW COLUMNS overhead)
const BASE = __ENV.PERF_BASE_URL || '';
const USER_ID = __ENV.PERF_TEST_USER_ID || '9201';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  vus: 25,
  duration: '60s',
  thresholds: {
    http_req_duration: ['p(95)<400'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const res = http.get(`${BASE}/get_messages.php?user_id=${USER_ID}&role=STUDENT`);
  check(res, { 'get_messages 200': (r) => r.status === 200 });
  sleep(4);
}
