import { test, expect } from '../config/fixtures';
import { StudentPage } from '../pages/StudentPage';

test.describe('Student Workspace (WEB-211..WEB-278)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
  });

  test('WEB-211: Student overview displays attendance percentage', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa@example.test', class_name: '10-A' },
    });
    await mockJson('get_student_attendance.php', {
      success: true,
      present: 171,
      absent: 29,
      total: 200,
      percent: 85.5,
    });
    const student = new StudentPage(page);
    await student.openOverview();
    await expect(page.getByText('85.5%')).toBeVisible();
    await expect(page.getByText('171 present · 29 absent · 200 recorded')).toBeVisible();
  });

  test('WEB-223: StudentClassesPage never invokes write-on-GET get_my_class.php', async ({ page, mockJson }) => {
    let calledGetMyClass = false;
    page.on('request', (req) => {
      if (req.url().includes('get_my_class.php')) calledGetMyClass = true;
    });
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa@example.test', class_name: '10-A' },
    });
    await mockJson('get_my_subjects.php', {
      success: true,
      subjects: [{ subject_name: 'Physics', teacher_name: 'QA Staff', schedule: 'Mon 9AM', progress: 60 }],
    });

    const student = new StudentPage(page);
    await student.openClasses();
    await expect(page.getByText('Physics')).toBeVisible();
    expect(calledGetMyClass).toBe(false);
  });

  test('WEB-235: StudentMaterialsPage exposes no delete button', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa@example.test', class_name: '10-A' },
    });
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 1, title: 'Ethics PDF', subject: 'Ethics', type: 'PDF', downloadUrl: 'http://localhost/Learnify/uploads/a.pdf' }],
    });
    const student = new StudentPage(page);
    await student.openMaterials();
    await expect(page.getByText('Ethics PDF')).toBeVisible();
    await expect(page.getByRole('button', { name: /delete/i })).toHaveCount(0);
  });

  test('WEB-261: StudentAiQuiz treats "No attempts found" as empty state', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', { success: true, subjects: ['Physics'], ai_ready: true });
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    const student = new StudentPage(page);
    await student.openQuiz();
    await expect(page.getByRole('combobox', { name: 'Subject' }).locator('option', { hasText: 'Physics' })).toHaveCount(1);
    await expect(page.getByRole('listitem').filter({ hasText: 'Physics' })).toBeVisible();
    await expect(page.getByText('No saved quiz attempts')).toBeVisible();
  });

  test('WEB-263: StudentAiQuiz rejects mismatched student_id in latest result', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', { success: true, subjects: ['Physics'], ai_ready: true });
    await mockJson('get_latest_quiz_result.php', {
      success: true,
      attempt: { attempt_id: 1, student_id: 9999, subject: 'Physics', total_questions: 5, correct_answers: 4, score: 80 },
    });
    const student = new StudentPage(page);
    await student.openQuiz();
    await expect(page.getByRole('alert')).toContainText(/different student account/i);
  });

  test('WEB-269: StudentQuizPlayer rejects start_quiz returning fewer than 5 questions', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', { success: true, subjects: ['Physics'], ai_ready: true });
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', {
      success: true,
      quiz_id: 'qa-q1',
      questions: [{ id: 1, question: 'Only one?', option_a: 'A', option_b: 'B', option_c: 'C', option_d: 'D' }],
    });
    const student = new StudentPage(page);
    await student.openQuiz();
    const subjectSelect = page.getByRole('combobox', { name: 'Subject' });
    await expect(subjectSelect).toBeEnabled();
    await subjectSelect.selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    await expect(page.getByRole('alert')).toContainText(/exactly 5 questions/i);
  });
});
