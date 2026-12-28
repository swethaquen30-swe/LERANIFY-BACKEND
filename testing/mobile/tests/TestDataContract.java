package com.example.learnify.qa;

/** Shared synthetic test data constants aligned to Learnify2 resources. */
public final class TestDataContract {
    private TestDataContract() {}

    public static final String ROLE_ADMIN = "Admin";
    public static final String ROLE_STAFF = "Staff";
    public static final String ROLE_STUDENT = "Student";

    public static final String DIFFICULTY_EASY = "Easy";
    public static final String DIFFICULTY_MEDIUM = "Medium";
    public static final String DIFFICULTY_HARD = "Hard";

    public static final String PREFS_NAME = "learnify_prefs";
    public static final String PREF_USER_ID = "user_id";
    public static final String PREF_ROLE = "role";

    public static final String ARG_API_BASE_URL = "apiBaseUrl";
    public static final String ARG_ADMIN_EMAIL = "adminEmail";
    public static final String ARG_ADMIN_PASSWORD = "adminPassword";
    public static final String ARG_STAFF_EMAIL = "staffEmail";
    public static final String ARG_STAFF_PASSWORD = "staffPassword";
    public static final String ARG_STUDENT_EMAIL = "studentEmail";
    public static final String ARG_STUDENT_PASSWORD = "studentPassword";
}
