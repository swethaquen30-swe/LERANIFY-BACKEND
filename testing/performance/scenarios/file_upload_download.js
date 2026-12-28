import http from 'k6/http';
import { check, sleep } from 'k6';

// PERF-155..180: Study materials listing & PDF download stress (staging only)
const BASE = __ENV.PERF_BASE_URL || '';
if (!BASE) throw new Error('PERF_BASE_URL must be set to an isolated staging server.');

export const options = {
  vus: 10,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<3000'],
    http_req_failed: ['rate<0.02'],
  },
};

export default function () {
  const listRes = http.get(`${BASE}/get_study_materials.php?class_name=10-A&subject=All`);
  check(listRes, { 'materials list 200': (r) => r.status === 200 });
  sleep(1);
}
