// Thin client for the Edu Learning API, used only to set up test data (accounts, enrolments, progress).
const BASE = (process.env.BASE_URL || 'https://testing.dev.mozark.ai') + '/api';

export const COURSES: Record<string, string> = {
  'full stack web development bootcamp': '6ace059738274c654ddb3269',
  'data science with python': '6ace059738274c654ddb326d',
};
export const courseId = (name: string) => {
  const id = COURSES[name.toLowerCase()];
  if (!id) throw new Error(`Unknown course "${name}"`);
  return id;
};

export type Learner = { id: string; name: string; email: string; password: string; token: string; user: any };

async function call(method: string, path: string, body?: any, token?: string) {
  const res = await fetch(BASE + path, {
    method,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  });
  const json: any = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`${method} ${path} → ${res.status} ${JSON.stringify(json).slice(0, 200)}`);
  return json;
}

const RUN = process.env.RUN_ID || Date.now().toString(36);
let seq = 0;
export const uniqueEmail = (tag = 'learner') => `e2e.${tag}.${RUN}.${process.pid}.${++seq}@example.com`;

export async function registerLearner(name = 'Asha Menon'): Promise<Learner> {
  const email = uniqueEmail();
  const password = 'E2ePass' + Math.floor(Math.random() * 1e6) + 'x';
  const r = await call('POST', '/auth/register', { name, email, password });
  return { id: r.user.id, name, email, password, token: r.token, user: r.user };
}

// Uses the server's Razorpay test mode: create-order then verify-payment enrols instantly.
export async function enrol(l: Learner, course: string, couponCode?: string) {
  const id = courseId(course);
  const start = new Date();
  const end = new Date(start.getTime() + 182 * 864e5);
  const iso = (d: Date) => d.toISOString().slice(0, 10);
  const order = await call('POST', '/payment/create-order', {
    userName: l.name, userEmail: l.email, userId: l.id, courseId: id, amount: 1500,
    startDate: iso(start), endDate: iso(end), ...(couponCode ? { couponCode } : {}),
  }, l.token);
  if (!order.testMode) throw new Error('Server is not in payment test mode; refusing to pay for real.');
  await call('POST', '/payment/verify-payment', {
    razorpay_order_id: order.data.orderId, razorpay_payment_id: `test_payment_${Date.now()}`,
    razorpay_signature: 'test_signature', userId: l.id,
  }, l.token);
  const prof = await call('GET', `/auth/profile/${l.id}`, undefined, l.token);
  l.user = { ...l.user, enrolledCourses: prof.user?.enrolledCourses ?? l.user.enrolledCourses };
  return order.data.orderId as string;
}

export async function completeLessons(l: Learner, course: string, count: number) {
  const id = courseId(course);
  const c = await call('GET', `/courses/${id}`);
  const lessons = c.data.modules.flatMap((m: any) => m.lessons.map((x: any) => ({ moduleId: m._id, lessonId: x._id })));
  for (const x of lessons.slice(0, count)) await call('POST', '/auth/progress', { userId: l.id, courseId: id, ...x }, l.token);
}

export async function saveToWishlist(l: Learner, course: string) {
  await call('POST', '/wishlist', { courseId: courseId(course) }, l.token);
}
